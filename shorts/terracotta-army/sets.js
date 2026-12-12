// Sets for the Terracotta Army Short. One world, several places far apart (fog hides each from the others):
//   PIT     Pit 1 at the origin: corridors, partition ridges, ranks facing east (+x), the unexcavated west end, the modern hall
//   FIELD   the dry 1974 field south of Xiyang village, the well, and a cutaway of what lies under it
//   SHOP    a Qin workshop with a kiln, c. 210 BC
//   MOUND   the first emperor's tomb mound, ~1.5 km west of the pits, with Mount Li to the south (+z)
import { THREE, rng, V, mat, mesh, box, rbox, cyl, at, mergeGeometries } from './engine.js';
import { warriorGeo, warriorGroup, warriorMesh, horseGeo, clayMat, bake, CLAY } from './warriors.js';

export const FIELD = V(3000, 0, 0);
export const SHOP = V(0, 0, -6000);
export const MOUND = V(-1500, 0, 30);
export const PIT = { x0: -60, x1: 62, z0: -29, z1: 29, floor: -5, ridge: -1.8 };
export const CUT = { w: 14, depth: 26, floor: -5.8, roof: -3.3, beam: -2.9, wellR: 0.85, wellZ: -0.45, wellBottom: -3.4, trench: 34 };
const sm = (c, rough = 0.85, extra = {}) => mat(c, { rough, flat: false, ...extra });

// ---------------- canvas textures ----------------
function canvasTex(w, h, draw, rep = [1, 1]) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
const speck = (g, w, h, n, cols, r, smin = 1, smax = 3) => { for (let i = 0; i < n; i++) { g.fillStyle = cols[Math.floor(r() * cols.length)]; const s = smin + r() * (smax - smin); g.fillRect(r() * w, r() * h, s, s); } };
export const TEX = {};
function makeTextures() {
  const r = rng(5);
  TEX.ground = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#c4a47a'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(${150 + r() * 40},${120 + r() * 30},${80 + r() * 20},0.16)`; g.beginPath(); g.arc(r() * w, r() * h, 10 + r() * 50, 0, 7); g.fill(); }
    speck(g, w, h, 2400, ['#b8966b', '#d2b48a', '#a98a62', '#cbb08b'], r, 1, 3); speck(g, w, h, 500, ['#8f9a5c', '#7e8c52', '#9aa565'], r, 2, 5); }, [1, 1]);
  TEX.wheat = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#c4a47a'; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 16) { g.fillStyle = '#7f9a4a'; g.fillRect(x + 3, 0, 9, h); speck(g, 9, h, 0, [], r); }
    for (let i = 0; i < 900; i++) { const x = Math.floor(r() * 16) * 16 + 3 + r() * 9; g.fillStyle = ['#6d8a3e', '#8fae55', '#74923f'][Math.floor(r() * 3)]; g.fillRect(x, r() * h, 2, 3 + r() * 5); } }, [1, 1]);
  TEX.brick = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#5e5a55'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < 8; y++) for (let x = 0; x < 4; x++) { const v = 100 + Math.floor(r() * 24); g.fillStyle = `rgb(${v},${v - 4},${v - 9})`; g.fillRect(x * 64 + 2 + (y % 2) * 32, y * 32 + 2, 60, 28); g.fillRect((x * 64 + 2 + (y % 2) * 32) - 256, y * 32 + 2, 60, 28); }
    speck(g, w, h, 1500, ['rgba(90,86,80,0.4)', 'rgba(170,164,150,0.35)', 'rgba(150,120,90,0.3)'], r, 1, 3); }, [1, 1]);
  TEX.earth = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#b89470'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 10 + Math.floor(r() * 8)) { g.fillStyle = `rgba(${120 + r() * 50},${95 + r() * 30},${65 + r() * 20},0.35)`; g.fillRect(0, y, w, 2 + r() * 3); }
    speck(g, w, h, 1800, ['#a8845f', '#c4a27c', '#9a7854', '#cfb08c'], r, 1, 3); }, [1, 1]);
  TEX.ridgeTop = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#b08c68'; g.fillRect(0, 0, w, h);
    for (let x = 0; x < w; x += 12) { g.fillStyle = `rgba(90,62,40,${0.25 + r() * 0.2})`; g.fillRect(x, 0, 3 + r() * 3, h); }
    speck(g, w, h, 1200, ['#a07c58', '#c2a07a', '#8e6c4a'], r, 1, 3); }, [1, 1]);
  TEX.timber = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#5b4030'; g.fillRect(0, 0, w, h);
    for (let x = 0; x < w; x += 22) { g.fillStyle = `rgb(${70 + r() * 30},${48 + r() * 20},${32 + r() * 14})`; g.fillRect(x + 1, 0, 20, h); g.fillStyle = 'rgba(30,20,14,0.5)'; g.fillRect(x, 0, 1.5, h); }
    speck(g, w, h, 700, ['rgba(40,28,20,0.5)', 'rgba(110,80,56,0.5)'], r, 1, 4); }, [1, 1]);
  // the cutaway face: strata from the surface down, mapped to x -14..14, y -8..0
  TEX.strata = canvasTex(1024, 512, (g, w, h) => {
    const Y = y => (-y / 8) * h; // y in metres (0 .. -8) -> pixel row
    const band = (y0, y1, c) => { g.fillStyle = c; g.fillRect(0, Y(y0), w, Y(y1) - Y(y0)); };
    band(0, -0.35, '#6f5a3e'); band(-0.35, -1.1, '#b8956a'); band(-1.1, -1.6, '#a98560'); band(-1.6, -2.55, '#c4a276'); band(-2.55, -2.9, '#8d6e50');
    band(-2.9, -3.3, '#5a3f2c'); // roof timbers
    band(-3.3, -5.8, '#a8835e'); band(-5.8, -6.1, '#7c776e'); band(-6.1, -8, '#b39069');
    for (let i = 0; i < 26; i++) { g.fillStyle = `rgba(80,60,40,${0.12 + r() * 0.12})`; g.fillRect(0, Y(-0.35 - r() * 2.5), w, 1 + r() * 2); }
    for (let x = 0; x < w; x += 18) { g.fillStyle = 'rgba(30,20,12,0.45)'; g.fillRect(x, Y(-2.9), 2, Y(-3.3) - Y(-2.9)); } // timber joints
    g.fillStyle = 'rgba(210,190,150,0.6)'; g.fillRect(0, Y(-2.86), w, 2); // mat layer
    speck(g, w, h, 6000, ['rgba(90,70,50,0.35)', 'rgba(220,200,170,0.3)', 'rgba(140,110,80,0.35)'], r, 1, 4);
    for (let i = 0; i < 160; i++) { g.fillStyle = ['#9a9488', '#7d776c', '#b5ad9c'][Math.floor(r() * 3)]; g.beginPath(); g.ellipse(r() * w, Y(-0.4 - r() * 7.4), 2 + r() * 5, 1.5 + r() * 3, r() * 3, 0, 7); g.fill(); }
    for (let i = 0; i < 70; i++) { g.strokeStyle = 'rgba(70,50,30,0.5)'; g.lineWidth = 1; g.beginPath(); const x = r() * w; g.moveTo(x, Y(-0.3)); g.lineTo(x + (r() - 0.5) * 20, Y(-0.5 - r() * 0.9)); g.stroke(); } // roots
  });
  TEX.tiles = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#55575b'; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 16) { g.fillStyle = '#6a6c70'; g.fillRect(x + 2, 0, 9, h); g.fillStyle = '#404246'; g.fillRect(x, 0, 2, h); } for (let y = 0; y < h; y += 24) { g.fillStyle = 'rgba(30,30,34,0.5)'; g.fillRect(0, y, w, 2); } });
  TEX.rammed = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#c8a984'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 14) { g.fillStyle = 'rgba(120,90,60,0.3)'; g.fillRect(0, y, w, 2); } speck(g, w, h, 1500, ['#b8976f', '#d4b892', '#a88760'], r, 1, 3); });
}

// ---------------- small props ----------------
export function makePhone() { const g = new THREE.Group(); at(mesh(rbox(0.075, 0.15, 0.012, 0.006), sm('#16181c', 0.3)), 0, 0, 0, g); return g; }
const woodM = () => sm('#7a5a3e', 0.85), ironM = () => sm('#4a4a4c', 0.5, { metal: 0.6 });
export function makeHoe() { const g = new THREE.Group(); at(mesh(box(0.045, 1.25, 0.045), woodM()), 0, 0.62, 0, g); const b = at(mesh(box(0.2, 0.025, 0.24), ironM()), 0, 1.22, 0.11, g); b.rotation.x = -0.25; return g; } // pivot at the grip end
export function makeShovel() { const g = new THREE.Group(); at(mesh(box(0.045, 1.1, 0.045), woodM()), 0, 0.55, 0, g); at(mesh(box(0.24, 0.3, 0.02), ironM()), 0, -0.12, 0, g); return g; }
export function makeBasket(col = '#b08a52') { const g = new THREE.Group(); at(mesh(cyl(0.26, 0.2, 0.26, 10), sm(col, 0.95)), 0, 0.13, 0, g); const h = at(mesh(new THREE.TorusGeometry(0.24, 0.015, 4, 12, Math.PI), sm(col, 0.9)), 0, 0.26, 0, g); return g; }
export function makeBucket() { const g = new THREE.Group(); at(mesh(cyl(0.17, 0.14, 0.3, 10), sm('#6b5038', 0.85)), 0, 0.15, 0, g); for (const y of [0.06, 0.24]) at(mesh(cyl(0.175, 0.175, 0.025, 10), ironM()), 0, y, 0, g); return g; }
export function makeTrowel() { const g = new THREE.Group(); at(mesh(box(0.03, 0.12, 0.03), woodM()), 0, 0.06, 0, g); const b = at(mesh(box(0.08, 0.004, 0.14), ironM()), 0, 0, 0.07, g); return g; }
export function makeBrush() { const g = new THREE.Group(); at(mesh(box(0.03, 0.2, 0.02), woodM()), 0, 0.1, 0, g); at(mesh(box(0.05, 0.07, 0.025), sm('#d8cbb0', 0.9)), 0, -0.03, 0, g); return g; }
const clayPiece = (w, h, d, seed) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), clayMat()); const p = m.geometry.attributes.position, R = rng(seed); for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) * (1 + (R() - 0.5) * 0.3), p.getY(i) * (1 + (R() - 0.5) * 0.3), p.getZ(i)); m.geometry.computeVertexNormals();
  const n = p.count, cols = new Float32Array(n * 3); const c = new THREE.Color(CLAY); for (let i = 0; i < n; i++) { cols[i * 3] = c.r; cols[i * 3 + 1] = c.g; cols[i * 3 + 2] = c.b; } m.geometry.setAttribute('color', new THREE.BufferAttribute(cols, 3)); m.castShadow = true; m.receiveShadow = true; return m; };
// a warrior head on its own (for the well and the finds on the mat)
export function warriorHead(o) { const w = warriorGroup({ lod: 'hero', ...o }); const { head, neck } = w.userData; neck.updateMatrixWorld(true);
  const g = new THREE.Group(); const hh = head.clone(); hh.position.set(0, 0, 0); g.add(hh); const nk = new THREE.Mesh(new THREE.BoxGeometry(0.17, 0.1, 0.17)); nk.userData.col = CLAY; nk.position.y = -0.03; g.add(nk);
  const m = new THREE.Mesh(bake(g), clayMat()); m.castShadow = m.receiveShadow = true; return m; }
export const pieceMesh = clayPiece;
// a broken-off part of a real warrior (same builder as the army), laid flat with its base at y = 0
export function brokenPiece(part) { const w = warriorGroup({ seed: 3, armor: 'plates', pose: 'sides', hair: 'knotR', stache: 'up', chin: 'tuft', brow: 0.2, lod: 'hero' }); const U = w.userData;
  let src; if (part === 'torso') { U.body.remove(U.neck, U.arms[0].sh, U.arms[1].sh); src = U.body; } else if (part === 'arm') src = U.arms[0].sh; else if (part === 'hand') src = U.arms[1].el; else src = U.legs[0].knee;
  if (src.parent) src.parent.remove(src); src.position.set(0, 0, 0); src.rotation.set(0, 0, 0); const g = new THREE.Group(); g.add(src); const geo = bake(g);
  if (part === 'torso') geo.rotateX(-Math.PI / 2); else geo.rotateZ(Math.PI / 2);
  geo.computeBoundingBox(); const b = geo.boundingBox; geo.translate(-(b.min.x + b.max.x) / 2, -b.min.y, -(b.min.z + b.max.z) / 2); geo.computeBoundingSphere();
  const m = new THREE.Mesh(geo, clayMat()); m.castShadow = m.receiveShadow = true; return m; }

// ---------------- low-poly trees ----------------
function bareTreeGeo(R, h = 6, col = '#5a4838') { const geos = []; const c = new THREE.Color();
  const add = (g, hex) => { const n = g.toNonIndexed(); c.set(hex); const cols = new Float32Array(n.attributes.position.count * 3); for (let i = 0; i < cols.length; i += 3) { cols[i] = c.r; cols[i + 1] = c.g; cols[i + 2] = c.b; } n.setAttribute('color', new THREE.BufferAttribute(cols, 3)); n.deleteAttribute('uv'); geos.push(n); };
  add(new THREE.CylinderGeometry(0.12 * h / 6, 0.2 * h / 6, h * 0.45, 5).translate(0, h * 0.225, 0), col);
  const branch = (x, y, z, len, ax, az, depth) => { const g = new THREE.CylinderGeometry(0.03 + depth * 0.03, 0.05 + depth * 0.04, len, 4).translate(0, len / 2, 0); g.rotateX(ax); g.rotateZ(az); g.translate(x, y, z); add(g, col);
    const ex = x + Math.sin(-az) * len * Math.cos(ax), ey = y + len * Math.cos(ax) * Math.cos(az), ez = z + Math.sin(ax) * len;
    if (depth > 0) for (let k = 0; k < 2; k++) branch(ex, ey, ez, len * 0.62, ax + (R() - 0.5) * 0.9, az + (k ? 0.5 : -0.5) + (R() - 0.5) * 0.3, depth - 1);
    else if (R() < 0.6) { const b = new THREE.IcosahedronGeometry(0.22 * h / 6, 0).translate(ex, ey, ez); add(b, ['#8aa25a', '#a3b86a', '#7d9450'][Math.floor(R() * 3)]); } };
  for (let k = 0; k < 4; k++) { const a = (k / 4) * Math.PI * 2 + R(); branch(0, h * 0.42, 0, h * 0.32, Math.cos(a) * 0.6, Math.sin(a) * 0.6, 2); }
  return mergeGeometries(geos); }
function poplarGeo(R, h = 13) { const geos = []; const c = new THREE.Color(); const add = (g, hex) => { const n = g.index ? g.toNonIndexed() : g; c.set(hex); const cols = new Float32Array(n.attributes.position.count * 3); for (let i = 0; i < cols.length; i += 3) { cols[i] = c.r; cols[i + 1] = c.g; cols[i + 2] = c.b; } n.setAttribute('color', new THREE.BufferAttribute(cols, 3)); n.deleteAttribute('uv'); geos.push(n); };
  add(new THREE.CylinderGeometry(0.12, 0.2, h * 0.5, 5).translate(0, h * 0.25, 0), '#6d665a');
  const cr = new THREE.IcosahedronGeometry(1, 0); cr.scale(1.3, h * 0.36, 1.3); cr.translate(0, h * 0.62, 0); add(cr, '#8f9a62');
  return mergeGeometries(geos); }

// ---------------- the world ----------------
export function buildWorld(scene) {
  makeTextures();
  const W = { G: {} }, R = rng(11);
  const grp = name => { const g = new THREE.Group(); scene.add(g); W.G[name] = g; return g; };
  const tex = (t, rx, ry) => { const c = t.clone(); c.needsUpdate = true; c.repeat.set(rx, ry); return c; };
  const texMat = (t, rx, ry, rough = 0.95, col = '#ffffff') => new THREE.MeshStandardMaterial({ map: tex(t, rx, ry), roughness: rough, color: col });

  // ===== ground: one big plane with holes (two versions: plain, and with the cutaway trench in front of the field's cut face) =====
  const groundGeo = (trench, noWell = false) => { const s = new THREE.Shape(); const E = 9000; s.moveTo(-E, -E); s.lineTo(E, -E); s.lineTo(E, E); s.lineTo(-E, E); s.lineTo(-E, -E);
    const hole = pts => { const h = new THREE.Path(); h.moveTo(pts[0][0], pts[0][1]); for (const p of pts.slice(1)) h.lineTo(p[0], p[1]); h.lineTo(pts[0][0], pts[0][1]); s.holes.push(h); };
    // shape y = -world z
    hole([[PIT.x0 - 2, -(PIT.z0 - 2)], [PIT.x0 - 2, -(PIT.z1 + 2)], [PIT.x1 + 2, -(PIT.z1 + 2)], [PIT.x1 + 2, -(PIT.z0 - 2)]].reverse());
    const fx = FIELD.x, fz = FIELD.z;
    if (trench) { const zc = CUT.wellZ, r = CUT.wellR, p0 = Math.asin(-zc / r), arcPts = []; if (!noWell) for (let k = 0; k <= 20; k++) { const ph = p0 + (k / 20) * (-Math.PI - 2 * p0); arcPts.push([fx + r * Math.cos(ph), -(fz + zc + r * Math.sin(ph))]); }
      hole([[fx - CUT.w, -(fz + CUT.trench)], [fx + CUT.w, -(fz + CUT.trench)], [fx + CUT.w, -fz], ...arcPts, [fx - CUT.w, -fz]]); }
    else { const h = new THREE.Path(); h.absarc(fx, -(fz + CUT.wellZ), CUT.wellR, 0, Math.PI * 2, true); s.holes.push(h); }
    const g = new THREE.ShapeGeometry(s, 24); g.rotateX(-Math.PI / 2); return g; };
  const gm = new THREE.MeshStandardMaterial({ map: TEX.ground, roughness: 1, color: '#ffffff' }); gm.map.repeat.set(1 / 7, 1 / 7);
  W.ground = mesh(groundGeo(false), gm, { cast: false }); scene.add(W.ground);
  W.groundCut = mesh(groundGeo(true), gm, { cast: false }); W.groundCut.visible = false; scene.add(W.groundCut);
  W.groundCutNoWell = mesh(groundGeo(true, true), gm, { cast: false }); W.groundCutNoWell.visible = false; scene.add(W.groundCutNoWell);
  W.groundMat = gm;

  // ===== Mount Li (south) and far hills =====
  { const geos = []; const RR = rng(21); const c = new THREE.Color();
    for (let i = 0; i < 46; i++) { const x = -7000 + i * 330 + RR() * 200, z = 2600 + RR() * 1800, hgt = 260 + RR() * 520, rad = 600 + RR() * 700;
      const g = new THREE.ConeGeometry(rad, hgt, 6 + Math.floor(RR() * 3), 1); g.rotateY(RR() * 3); g.scale(1, 1, 0.6 + RR() * 0.4); g.translate(x, hgt / 2 - 10, z); const n = g.toNonIndexed(); c.set(['#7d8a78', '#8a9480', '#73806f', '#8f8f7a'][Math.floor(RR() * 4)]);
      const cols = new Float32Array(n.attributes.position.count * 3); for (let k = 0; k < cols.length; k += 3) { cols[k] = c.r; cols[k + 1] = c.g; cols[k + 2] = c.b; } n.setAttribute('color', new THREE.BufferAttribute(cols, 3)); n.deleteAttribute('uv'); geos.push(n); }
    W.mountains = mesh(mergeGeometries(geos), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, flatShading: true }), { cast: false }); W.mountains.userData.noAO = true; scene.add(W.mountains); }
  // ===== blocky clouds (the channel's look) =====
  W.clouds = [];
  { const cm = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 1, emissive: '#ffffff', emissiveIntensity: 0.25 }); const RR = rng(31);
    for (const C of [FIELD, V(0, 0, 0), MOUND, SHOP]) for (let i = 0; i < 9; i++) { const g = new THREE.Group(); const n = 2 + Math.floor(RR() * 3);
      for (let k = 0; k < n; k++) at(mesh(rbox(40 + RR() * 50, 14 + RR() * 12, 30 + RR() * 30, 5), cm, { cast: false }), k * 32 - n * 14 + RR() * 10, RR() * 8, (RR() - 0.5) * 20, g);
      const a = RR() * Math.PI * 2, rr = 500 + RR() * 1300; g.position.set(C.x + Math.cos(a) * rr, 260 + RR() * 200, C.z + Math.sin(a) * rr); g.rotation.y = RR() * 3; g.userData.noAO = true; scene.add(g); W.clouds.push(g); } }
  // ===== scattered trees across the plain (instanced) =====
  { const variants = [0, 1, 2].map(k => bareTreeGeo(rng(40 + k), 5 + k * 1.5)); const pop = poplarGeo(rng(49)); const tm = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, flatShading: true });
    const spots = [[], [], [], []]; const RR = rng(43);
    const ok = (x, z) => !(Math.abs(x) < 140 && Math.abs(z) < 140) && !(Math.abs(x - FIELD.x) < 26 && z > -12 && z < 60) && !(Math.abs(x - SHOP.x) < 60 && Math.abs(z - SHOP.z) < 60) && Math.hypot(x - MOUND.x, z - MOUND.z) > 260;
    for (let i = 0; i < 900; i++) { const C = [FIELD, FIELD, V(0, 0, 0), MOUND, SHOP][i % 5]; const x = C.x + (RR() - 0.5) * 1400, z = C.z + (RR() - 0.5) * 1400; if (!ok(x, z)) continue; spots[RR() < 0.25 ? 3 : Math.floor(RR() * 3)].push([x, z, RR()]); }
    // a few near the field, placed by hand (away from the well and the cutaway trench)
    for (const [dx, dz, k] of [[-9, -6, 0], [-14, -14, 1], [8, -10, 2], [16, -4, 0], [-20, 2, 2], [22, 8, 1], [-7, -24, 3], [12, -26, 3], [30, -18, 0], [-32, -20, 1], [36, 12, 3], [-30, 18, 3]]) spots[k].push([FIELD.x + dx, FIELD.z + dz, 0.5]);
    W.trees = [];
    spots.forEach((S, k) => { const im = new THREE.InstancedMesh(k === 3 ? pop : variants[k], tm, S.length); const m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
      S.forEach(([x, z, s], i) => { q.setFromEuler(new THREE.Euler(0, s * 6.28, 0)); const sc = 0.8 + s * 0.5; m4.compose(V(x, 0, z), q, V(sc, sc, sc)); im.setMatrixAt(i, m4); });
      im.castShadow = true; im.receiveShadow = true; scene.add(im); W.trees.push(im); }); }

  buildField(W, grp('field'), grp('fieldNear'), grp('cut'), grp('shaft'), texMat, grp('sect'));
  buildPit(W, grp('pit'), grp('hall'), grp('dig'), grp('roof210'), texMat);
  buildShop(W, grp('shop'), texMat);
  buildTomb(W, grp('tomb'), texMat);
  return W;
}

// ================= the 1974 field, the well, the cutaway =================
function buildField(W, G, near, cutG, shaftG, texMat, sectG) {
  const R = rng(61); const F = FIELD;
  // winter wheat strips and dry fallow (the drought spring of 1974)
  const wm = texMat(TEX.wheat, 1, 1, 1);
  for (const [x0, z0, w, d] of [[-80, -70, 60, 50], [-80, -10, 60, 40], [30, -70, 70, 45], [40, 12, 50, 60], [-75, 45, 55, 50], [-140, -30, 50, 70], [90, -40, 60, 80]]) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), wm.clone()); m.material.map = TEX.wheat.clone(); m.material.map.needsUpdate = true; m.material.map.repeat.set(w / 6, d / 6); m.rotation.x = -Math.PI / 2; m.position.set(F.x + x0 + w / 2, 0.015, F.z + z0 + d / 2); m.receiveShadow = true; G.add(m); }
  // field banks (low earth ridges) and a dirt track
  for (const [x0, z0, x1, z1] of [[-82, -12, -18, -12], [28, -22, 100, -22], [-20, -72, -20, 40], [38, -72, 38, 75]]) { const L = Math.hypot(x1 - x0, z1 - z0); const b = at(mesh(rbox(L, 0.35, 0.9, 0.15), sm('#b99a72', 1)), F.x + (x0 + x1) / 2, 0.1, F.z + (z0 + z1) / 2, G); b.rotation.y = -Math.atan2(z1 - z0, x1 - x0); }
  // the village of Xiyang, to the north: rammed-earth walls and grey tile roofs
  { const wallM = texMat(TEX.rammed, 2, 1, 1), roofM = texMat(TEX.tiles, 3, 1, 0.8);
    for (let i = 0; i < 26; i++) { const x = F.x - 120 + (i % 9) * 30 + (R() - 0.5) * 8, z = F.z - 150 - Math.floor(i / 9) * 26 + (R() - 0.5) * 6, w = 9 + R() * 5, d = 6 + R() * 2, h = 3.2;
      const hs = at(new THREE.Group(), x, 0, z, G); hs.rotation.y = (R() - 0.5) * 0.15;
      at(mesh(box(w, h, d), wallM), 0, h / 2, 0, hs);
      const roof = at(mesh(new THREE.CylinderGeometry(0.01, d * 0.72, w + 0.6, 3, 1), roofM), 0, h + 0.9, 0, hs); roof.rotation.z = Math.PI / 2; roof.rotation.y = 0; roof.scale.set(1, 1, 1); roof.rotation.x = Math.PI;
      at(mesh(box(w + 4, 2.2, 0.5), wallM), 0, 1.1, d / 2 + 4, hs); } }
  // ---- the well: spoil heap, a wooden tripod with a pulley, rope and bucket ----
  const wz = F.z + CUT.wellZ;
  W.well = { x: F.x, z: wz, r: CUT.wellR };
  { const heapM = sm('#c9a77c', 1); const RR = rng(71);
    W.heapBack = new THREE.Group(); W.heapFront = new THREE.Group(); near.add(W.heapBack, W.heapFront);
    for (let i = 0; i < 26; i++) { const a = (i / 26) * Math.PI * 2 + RR() * 0.2; const rr = CUT.wellR + 0.6 + RR() * 1.4; const x = Math.cos(a) * rr, z = Math.sin(a) * rr;
      const m = at(mesh(new THREE.IcosahedronGeometry(0.5 + RR() * 0.5, 0), heapM), F.x + x, -0.1, wz + z, (wz + z + 1.15 > F.z) ? W.heapFront : W.heapBack); m.scale.set(1.3, 0.45 + RR() * 0.3, 1.1); m.rotation.y = RR() * 3; }
    // a lip of packed earth around the hole
    const lip = at(mesh(new THREE.TorusGeometry(CUT.wellR + 0.12, 0.14, 5, 18), sm('#b8956a', 1)), F.x, 0.0, wz, near); lip.rotation.x = Math.PI / 2; lip.scale.z = 0.6; W.wellLip = lip;
    // tripod (legs all behind the cut line so the cutaway can keep it)
    W.tripod = new THREE.Group(); near.add(W.tripod); const top = V(F.x, 3.1, wz);
    for (const [dx, dz] of [[-1.5, -1.3], [1.5, -1.3], [0, -2.4]]) { const foot = V(F.x + dx, 0, wz + dz), mid = foot.clone().add(top).multiplyScalar(0.5), L = foot.distanceTo(top); const leg = at(mesh(cyl(0.05, 0.07, L, 6), sm('#6e5238', 0.9)), mid.x, mid.y, mid.z, W.tripod); leg.lookAt(top); leg.rotateX(Math.PI / 2); }
    at(mesh(cyl(0.12, 0.12, 0.08, 10), sm('#5a4430', 0.8)), top.x, top.y - 0.18, top.z, W.tripod).rotation.x = Math.PI / 2;
    W.rope = at(mesh(cyl(0.012, 0.012, 1, 4), sm('#c8b48a', 0.9), { cast: false }), top.x, 0, top.z, W.tripod);
    W.bucket = makeBucket(); near.add(W.bucket);
    W.tools = new THREE.Group(); near.add(W.tools);
    const sh1 = makeShovel(); sh1.position.set(F.x + 2.0, 0.55, wz - 1.6); sh1.rotation.set(0.25, 0.4, 0.3); W.tools.add(sh1);
    const pole = at(mesh(box(1.7, 0.05, 0.06), sm('#8a6a44', 0.9)), F.x - 2.4, 0.06, wz - 2.1, W.tools); pole.rotation.y = 0.5;
    for (const s of [-1, 1]) { const b = makeBasket(); b.position.set(F.x - 2.4 + Math.cos(0.5) * 0.85 * s, 0, wz - 2.1 - Math.sin(0.5) * 0.85 * s); W.tools.add(b); }
    const jacket = at(mesh(box(0.7, 0.05, 0.5), sm('#3d5a7a', 0.95)), F.x + 2.6, 0.03, wz - 2.8, W.tools); jacket.rotation.y = 0.8; }
  // the finds laid out on a straw mat, beside the well (shown from shot 3)
  W.mat = at(mesh(box(2.0, 0.02, 1.3), sm('#c9b27a', 1)), F.x - 4.8, 0.02, wz + 1.4, near); W.mat.rotation.y = Math.PI / 2 + 0.15;
  W.finds = [];
  { const head = warriorHead({ seed: 3, hair: 'knotR', stache: 'up', chin: 'tuft', brow: 0.2 }); W.finds.push(head);
    const torso = brokenPiece('torso'), arm = brokenPiece('arm'), hand = brokenPiece('hand'), leg = brokenPiece('leg');
    W.finds.push(torso, arm, hand, leg); W.finds.forEach(m => near.add(m));
    W.arrowhead = at(mesh(new THREE.ConeGeometry(0.02, 0.09, 3), sm('#5f7a5c', 0.4, { metal: 0.6 })), 0, 0, 0, near); }
  // the "ghost" of the whole soldier the pieces came from
  W.ghost = warriorMesh({ seed: 3, armor: 'plates', pose: 'spear', hair: 'knotR', stache: 'up', chin: 'tuft', brow: 0.2, lod: 'hero' }, 'ghost'); W.ghost.material.emissive.set('#ffb446'); W.ghost.material.color = new THREE.Color('#ffe2a8'); W.ghost.castShadow = false; W.ghost.userData.noAO = true; near.add(W.ghost);
  // ---- the full shaft (for the shot inside the well) ----
  { const sm2 = new THREE.MeshStandardMaterial({ map: (() => { const t = TEX.earth.clone(); t.needsUpdate = true; t.repeat.set(4, 2); return t; })(), roughness: 1, side: THREE.BackSide, color: '#e8dcc8' });
    const sh = at(mesh(new THREE.CylinderGeometry(CUT.wellR, CUT.wellR, -CUT.wellBottom, 20, 1, true), sm2), F.x, CUT.wellBottom / 2, wz, shaftG); sh.receiveShadow = true;
    const fl = at(mesh(new THREE.CircleGeometry(CUT.wellR, 20), sm('#a9865f', 1)), F.x, CUT.wellBottom, wz, shaftG); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; W.shaftFloor = fl;
    W.wellHead = warriorHead({ seed: 3, hair: 'knotR', stache: 'up', chin: 'tuft', brow: 0.2 }); shaftG.add(W.wellHead);
    W.soilCap = new THREE.Group(); shaftG.add(W.soilCap); const RR = rng(81);
    for (let i = 0; i < 9; i++) at(mesh(new THREE.IcosahedronGeometry(0.11 + RR() * 0.08, 0), sm('#a07c56', 1)), (RR() - 0.5) * 0.36, RR() * 0.12, (RR() - 0.5) * 0.3, W.soilCap).scale.y = 0.7;
    W.shaftLight = new THREE.SpotLight('#ffe2b8', 0, 9, 0.7, 0.6, 1.2); W.shaftLight.position.set(F.x, 2.5, wz); W.shaftLight.target.position.set(F.x, CUT.wellBottom, wz); shaftG.add(W.shaftLight, W.shaftLight.target); }
  // ---- the cutaway: what lay under the well ----
  { const w = CUT.w, D = CUT.depth;
    const corr = [[-7, -3.8], [-1.6, 1.6], [3.8, 7]];
    const s = new THREE.Shape(); const xc = Math.sqrt(CUT.wellR ** 2 - CUT.wellZ ** 2); const pts = [[-w, -8], [w, -8], [w, 0], [xc, 0], [xc, CUT.roof], [1.6, CUT.roof], [1.6, CUT.floor], [-1.6, CUT.floor], [-1.6, CUT.roof], [-xc, CUT.roof], [-xc, 0], [-w, 0]];
    s.moveTo(...pts[0]); for (const p of pts.slice(1)) s.lineTo(...p); s.lineTo(...pts[0]);
    for (const [a, b] of [corr[0], corr[2]]) { const h = new THREE.Path(); h.moveTo(a, CUT.floor); h.lineTo(a, CUT.roof); h.lineTo(b, CUT.roof); h.lineTo(b, CUT.floor); h.lineTo(a, CUT.floor); s.holes.push(h); }
    const st = TEX.strata.clone(); st.needsUpdate = true; st.repeat.set(1 / (2 * w), 1 / 8); st.offset.set(0.5, 1); const faceM = new THREE.MeshStandardMaterial({ map: st, roughness: 1 });
    W.cutWell = new THREE.Group(); W.cutNoWell = new THREE.Group(); cutG.add(W.cutWell, W.cutNoWell);
    const face = at(mesh(new THREE.ShapeGeometry(s), faceM, { cast: false }), F.x, 0, F.z, W.cutWell); face.receiveShadow = true; W.cutFace = face;
    { const s2 = new THREE.Shape(); s2.moveTo(-w, -8); s2.lineTo(w, -8); s2.lineTo(w, 0); s2.lineTo(-w, 0); s2.lineTo(-w, -8);
      for (const [a, b] of corr) { const h = new THREE.Path(); h.moveTo(a, CUT.floor); h.lineTo(a, CUT.roof); h.lineTo(b, CUT.roof); h.lineTo(b, CUT.floor); h.lineTo(a, CUT.floor); s2.holes.push(h); }
      const f2 = at(mesh(new THREE.ShapeGeometry(s2), faceM, { cast: false }), F.x, 0, F.z, W.cutNoWell); f2.receiveShadow = true; }
    // trench walls (left, right) and floor in front of the face
    const em = (rx, ry) => new THREE.MeshStandardMaterial({ map: (() => { const t = TEX.earth.clone(); t.needsUpdate = true; t.repeat.set(rx, ry); return t; })(), roughness: 1, color: '#d8c8b0' });
    for (const sgn of [-1, 1]) { const p = at(mesh(new THREE.PlaneGeometry(CUT.trench, 8), em(CUT.trench / 4, 2), { cast: false }), F.x + sgn * w, -4, F.z + CUT.trench / 2, cutG); p.rotation.y = -sgn * Math.PI / 2; }
    const tf = at(mesh(new THREE.PlaneGeometry(2 * w, CUT.trench), em(7, 8), { cast: false }), F.x, -8, F.z + CUT.trench / 2, cutG); tf.rotation.x = -Math.PI / 2;
    // the well alone in section (for the strike): same face, solid earth under the well floor
    { const s3 = new THREE.Shape(); const q = [[-w, -8], [w, -8], [w, 0], [xc, 0], [xc, CUT.wellBottom], [-xc, CUT.wellBottom], [-xc, 0], [-w, 0]]; s3.moveTo(...q[0]); for (const p of q.slice(1)) s3.lineTo(...p); s3.lineTo(...q[0]);
      const f3 = at(mesh(new THREE.ShapeGeometry(s3), faceM, { cast: false }), F.x, 0, F.z, sectG); f3.receiveShadow = true;
      for (const sgn of [-1, 1]) { const p = at(mesh(new THREE.PlaneGeometry(CUT.trench, 8), em(CUT.trench / 4, 2), { cast: false }), F.x + sgn * w, -4, F.z + CUT.trench / 2, sectG); p.rotation.y = -sgn * Math.PI / 2; }
      const tf3 = at(mesh(new THREE.PlaneGeometry(2 * w, CUT.trench), em(7, 8), { cast: false }), F.x, -8, F.z + CUT.trench / 2, sectG); tf3.rotation.x = -Math.PI / 2; }
    // corridors: brick floor, earth walls, timber ceiling
    const brick = new THREE.MeshStandardMaterial({ map: (() => { const t = TEX.brick.clone(); t.needsUpdate = true; t.repeat.set(1.6, D / 2); return t; })(), roughness: 0.95 });
    const tim = new THREE.MeshStandardMaterial({ map: (() => { const t = TEX.timber.clone(); t.needsUpdate = true; t.repeat.set(1.5, D / 3); return t; })(), roughness: 0.95 });
    for (const [a, b] of corr) { const cx = (a + b) / 2, cw = b - a;
      const f = at(mesh(new THREE.PlaneGeometry(cw, D), brick, { cast: false }), F.x + cx, CUT.floor, F.z - D / 2, cutG); f.rotation.x = -Math.PI / 2; f.receiveShadow = true;
      const c = at(mesh(new THREE.PlaneGeometry(cw, D), tim, { cast: false }), F.x + cx, CUT.roof, F.z - D / 2, cutG); c.rotation.x = Math.PI / 2;
      for (const [x, ry] of [[a, Math.PI / 2], [b, -Math.PI / 2]]) { const p = at(mesh(new THREE.PlaneGeometry(D, CUT.roof - CUT.floor), em(D / 4, 1), { cast: false }), F.x + x, (CUT.roof + CUT.floor) / 2, F.z - D / 2, cutG); p.rotation.y = ry; p.receiveShadow = true; }
      const end = at(mesh(new THREE.PlaneGeometry(cw, CUT.roof - CUT.floor), sm('#2a2018', 1), { cast: false }), F.x + cx, (CUT.roof + CUT.floor) / 2, F.z - D, cutG); }
    // the half shaft (cut in two by the face)
    const hs = at(mesh(new THREE.CylinderGeometry(CUT.wellR, CUT.wellR, -CUT.roof, 18, 1, true, Math.acos(-CUT.wellZ / CUT.wellR), Math.PI * 2 - 2 * Math.acos(-CUT.wellZ / CUT.wellR)), new THREE.MeshStandardMaterial({ map: (() => { const t = TEX.earth.clone(); t.needsUpdate = true; t.repeat.set(3, 2); return t; })(), roughness: 1, side: THREE.BackSide, color: '#d0c0a8' }), { cast: false }), F.x, CUT.roof / 2, F.z + CUT.wellZ, W.cutWell);
    // the buried ranks, facing the viewer; a few nearest are detailed
    const ranks = []; for (let zi = 0; zi < 19; zi++) for (const [a, b] of corr) for (let c = 0; c < 4; c++) ranks.push([F.x + (a + b) / 2 + (c - 1.5) * 0.78, F.z - 1.05 - zi * 1.32, zi]);
    const RR = rng(91); const nearOnes = ranks.filter(p => p[2] < 2), farOnes = ranks.filter(p => p[2] >= 2);
    for (const [x, z] of nearOnes) { const m = warriorMesh({ seed: Math.floor(RR() * 1e6), lod: 'mid', armor: RR() < 0.6 ? 'plates' : 'robe', pose: RR() < 0.7 ? 'spear' : 'sides' }); m.position.set(x, CUT.floor, z); m.rotation.y = (RR() - 0.5) * 0.08; cutG.add(m); }
    const fv = [0, 1, 2, 3].map(k => warriorGeo({ seed: 300 + k, lod: 'far', armor: k % 2 ? 'robe' : 'plates', pose: k < 2 ? 'spear' : 'sides' }));
    fv.forEach((g, k) => { const S = farOnes.filter((_, i) => i % 4 === k); const im = new THREE.InstancedMesh(g, clayMat(), S.length); const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), c = new THREE.Color();
      S.forEach(([x, z], i) => { q.setFromEuler(new THREE.Euler(0, (RR() - 0.5) * 0.1, 0)); m4.compose(V(x, CUT.floor, z), q, V(1, 1, 1)); im.setMatrixAt(i, m4); c.setScalar(0.92 + RR() * 0.12); im.setColorAt(i, c); });
      im.castShadow = true; im.receiveShadow = true; cutG.add(im); });
    // warm glow in each corridor
    W.cutLights = corr.map(([a, b]) => { const l = new THREE.PointLight('#ffb070', 0, 16, 1.4); l.position.set(F.x + (a + b) / 2, CUT.roof - 0.5, F.z - 3.5); cutG.add(l); return l; });
  }
}

// ================= Pit 1, the hall, the dig, the 210 BC roof =================
function buildPit(W, G, hall, dig, roof210, texMat) {
  const R = rng(101), F = PIT, depth = -F.floor;
  // corridor layout across z: flank, ridge, 9 x (corridor + ridge), flank
  const lay = []; let z = F.z0; const push = (kind, w) => { lay.push({ kind, a: z, b: z + w, c: z + w / 2, w }); z += w; };
  push('flank', 3.0); push('ridge', 2.2); for (let i = 0; i < 9; i++) { push('corr', 3.2); push('ridge', i < 8 ? 2.2 : 2.2); } push('flank', F.z1 - z);
  W.lay = lay; const corrs = lay.filter(l => l.kind === 'corr'); W.corrs = corrs;
  const xr0 = -52, xr1 = 51.5; // ridges run between the two transverse corridors
  const earthM = (rx, ry, col = '#ffffff') => texMat(TEX.earth, rx, ry, 1, col);
  // floor
  const fl = at(mesh(new THREE.PlaneGeometry(F.x1 - F.x0, F.z1 - F.z0), texMat(TEX.brick, (F.x1 - F.x0) / 2.5, (F.z1 - F.z0) / 2.5, 0.95), { cast: false }), (F.x0 + F.x1) / 2, F.floor, 0, G); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true;
  // pit walls (inner faces) and the ground lip around (the ground plane's hole is 2 m larger)
  const wallsDef = [[(F.x0 + F.x1) / 2, F.z0 - 1, F.x1 - F.x0 + 4, 2], [(F.x0 + F.x1) / 2, F.z1 + 1, F.x1 - F.x0 + 4, 2], [F.x0 - 1, 0, 2, F.z1 - F.z0], [F.x1 + 1, 0, 2, F.z1 - F.z0]];
  for (const [x, zz, w, d] of wallsDef) { const m = at(mesh(box(w, depth, d), earthM(Math.max(w, d) / 5, depth / 5)), x, F.floor / 2, zz, G); m.receiveShadow = true; m.castShadow = true; }
  // partition ridges (rammed earth) with timber imprints on top
  const topM = texMat(TEX.ridgeTop, (xr1 - xr0) / 6, 1, 1);
  for (const l of lay.filter(l => l.kind === 'ridge')) { const h = F.ridge - F.floor; const m = at(mesh(box(xr1 - xr0, h, l.w), [earthM((xr1 - xr0) / 5, 1), earthM((xr1 - xr0) / 5, 1), topM, topM, earthM(1, 1), earthM(1, 1)]), (xr0 + xr1) / 2, F.floor + h / 2, l.c, G); m.receiveShadow = true; m.castShadow = true; }
  // unexcavated west part: corridors still full of earth
  const fillX0 = F.x0, fillX1 = -21;
  for (const l of lay.filter(l => l.kind !== 'ridge')) { const h = F.ridge - F.floor - 0.25; const m = at(mesh(box(fillX1 - fillX0, h, l.w + 0.02), earthM((fillX1 - fillX0) / 5, 1, '#e6d6c0')), (fillX0 + fillX1) / 2, F.floor + h / 2, l.c, G); m.receiveShadow = true;
    // the ragged excavation face
    for (let k = 0; k < 5; k++) { const b = at(mesh(new THREE.IcosahedronGeometry(0.6 + R() * 0.5, 0), sm('#b39070', 1)), fillX1 + 0.2 + R() * 0.8, F.floor + 0.3 + R() * (h - 0.6), l.c + (R() - 0.5) * (l.w - 0.8), G); b.scale.set(0.8, 0.7, 0.9); } }
  // ---- the army ----
  const slots = []; // [x, z, yaw, role]
  for (let row = 0; row < 3; row++) for (let zz = F.z0 + 1.2; zz < F.z1 - 0.9; zz += 1.2) slots.push([F.x1 - 2.3 - row * 1.3, zz, Math.PI / 2, 'van']);
  const chariotAt = { 1: 44, 3: 30, 5: 44, 7: 30 };
  corrs.forEach((l, ci) => { for (let x = 49.8, rank = 0; x > -17; x -= 1.32, rank++) { const ch = chariotAt[ci]; if (ch !== undefined && x < ch + 2.6 && x > ch - 4.4) continue; if (ci === 4 && x < -6) continue;
    for (let c = 0; c < 4; c++) slots.push([x, l.c + (c - 1.5) * 0.78, Math.PI / 2, rank < 2 && ci === 4 ? 'hero' : 'corr', rank, ci, c]); } });
  for (const l of lay.filter(l => l.kind === 'flank')) for (let x = 49.8; x > -17; x -= 1.32) { const out = l.c < 0 ? Math.PI : 0; slots.push([x, l.c + (l.c < 0 ? -0.4 : 0.4), out, 'flank']); slots.push([x, l.c + (l.c < 0 ? 0.6 : -0.6), Math.PI / 2, 'flank']); }
  W.slots = slots;
  const RR = rng(123);
  const style = (seed, role) => { const r = rng(seed); const armor = role === 'van' ? 'robe' : (r() < 0.68 ? 'plates' : 'robe'); const hair = armor === 'robe' ? (r() < 0.8 ? 'knotR' : 'knotC') : ['knotR', 'knotR', 'braid', 'cap', 'knotC'][Math.floor(r() * 5)];
    return { seed, armor, hair, pose: role === 'van' ? (r() < 0.8 ? 'spear' : 'sides') : (r() < 0.75 ? 'spear' : 'sides') }; };
  // heroes: hand-picked variety for the close-ups (front two ranks of the middle corridor)
  const HERO = [
    { stache: 'up', chin: 'tuft', hair: 'knotR', armor: 'plates', brow: 0.32, wide: 0.42 },
    { stache: 'droop', chin: 0, hair: 'braid', armor: 'plates', brow: 0.12, wide: 0.39 },
    { stache: 'full', chin: 'goatee', hair: 'cap', armor: 'plates', brow: 0.22, wide: 0.43 },
    { stache: 0, chin: 0, hair: 'knotC', armor: 'robe', brow: 0.05, wide: 0.38 },
    { stache: 'thin', chin: 'beard', hair: 'knotR', armor: 'plates', brow: 0.28, wide: 0.41 },
    { stache: 'up', chin: 'goatee', hair: 'officer', armor: 'officer', brow: 0.18, wide: 0.42, pose: 'general' },
    { stache: 'droop', chin: 'tuft', hair: 'knotR', armor: 'robe', brow: 0.35, wide: 0.4 },
    { stache: 'full', chin: 0, hair: 'braid', armor: 'plates', brow: 0.15, wide: 0.39 },
  ];
  W.heroes = [];
  const MID_N = 18, FAR_N = 6;
  const midGeo = Array.from({ length: MID_N }, (_, k) => { const s = style(1000 + k, k < 5 ? 'van' : 'corr'); return { geo: warriorGeo({ ...s, lod: 'mid' }), van: k < 5 }; });
  const farGeo = Array.from({ length: FAR_N }, (_, k) => warriorGeo({ ...style(2000 + k, k < 2 ? 'van' : 'corr'), lod: 'far' }));
  const midSlots = midGeo.map(() => []), farSlots = farGeo.map(() => []);
  for (const s of slots) { const [x, zz, yaw, role, rank] = s;
    if (role === 'hero') { const h = HERO[(s[6] || 0) + (rank || 0) * 4]; const m = warriorMesh({ seed: 500 + W.heroes.length, lod: 'hero', pose: 'spear', ...h }); m.position.set(x, F.floor, zz); m.rotation.y = yaw; G.add(m); W.heroes.push(m); continue; }
    const isNear = role === 'van' || x > 38; const jit = (RR() - 0.5) * 0.06;
    if (isNear) { const pool = role === 'van' ? [0, 1, 2, 3, 4] : [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17]; midSlots[pool[Math.floor(RR() * pool.length)]].push([x, zz, yaw + jit]); }
    else { const pool = role === 'van' ? [0, 1] : [2, 3, 4, 5]; farSlots[pool[Math.floor(RR() * pool.length)]].push([x, zz, yaw + jit]); } }
  const inst = (geo, S) => { const im = new THREE.InstancedMesh(geo, clayMat(), Math.max(1, S.length)); im.count = S.length; const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), c = new THREE.Color();
    S.forEach(([x, zz, yaw], i) => { q.setFromEuler(new THREE.Euler(0, yaw, 0)); m4.compose(V(x, F.floor, zz), q, V(1, 1, 1)); im.setMatrixAt(i, m4); c.setScalar(0.92 + RR() * 0.12); im.setColorAt(i, c); });
    im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false; G.add(im); return im; };
  midGeo.forEach((g, k) => inst(g.geo, midSlots[k])); farGeo.forEach((g, k) => inst(g, farSlots[k]));
  W.armyCount = slots.length;
  // chariot teams: four horses abreast, crew of three behind (the wooden chariots themselves rotted away)
  const hg = [horseGeo({ seed: 1 }), horseGeo({ seed: 2 })];
  for (const [ci, x] of Object.entries(chariotAt)) { const l = corrs[ci];
    for (let k = 0; k < 4; k++) { const m = new THREE.Mesh(hg[k % 2], clayMat()); m.position.set(x + 0.6, F.floor, l.c + (k - 1.5) * 0.76); m.rotation.y = Math.PI / 2; m.castShadow = m.receiveShadow = true; G.add(m); }
    for (let k = 0; k < 3; k++) { const m = warriorMesh({ seed: 700 + ci * 3 + k, lod: 'mid', armor: 'plates', hair: k === 1 ? 'cap' : 'knotR', pose: k === 1 ? 'general' : 'sides' }); m.position.set(x - 3.0, F.floor, l.c + (k - 1) * 0.9); m.rotation.y = Math.PI / 2; G.add(m); } }
  // broken, fallen figures near the excavation edge
  W.fallen = [];
  for (let i = 0; i < 18; i++) { const l = corrs[i % 9]; const x = -20 + R() * 4.5, zz = l.c + (R() - 0.5) * 2.2;
    if (i % 3 === 0) { const h = warriorHead({ seed: 900 + i }); h.position.set(x, F.floor + 0.18, zz); h.rotation.set(R() * 0.6, R() * 6, 1.3 + R() * 0.4); G.add(h); continue; }
    const m = warriorMesh({ seed: 900 + i, lod: 'mid', armor: R() < 0.5 ? 'plates' : 'robe' }); m.position.set(x, F.floor + 0.33, zz); m.rotation.set(0, R() * 6, Math.PI / 2 - 0.1 + R() * 0.2); m.scale.y = 0.62 + R() * 0.3; G.add(m); W.fallen.push(m); }

  // ===== the dig, 1974-76: in the middle corridor at the excavation edge =====
  { const l = corrs[4]; W.digAt = V(-17.5, F.floor, l.c);
    const lay2 = [[-18.6, -0.6, 1.4, 0.2], [-19.2, 0.7, 1.7, 2.6], [-17.6, 1.0, 1.5, 5.4]];
    for (const [x, dz, rz, ry] of lay2) { const m = warriorMesh({ seed: 950 + Math.floor(x * 10), lod: 'hero', armor: 'plates', hair: 'knotR' }); m.position.set(x, F.floor + 0.34, l.c + dz); m.rotation.set(0, ry, rz); dig.add(m); }
    W.digHead = warriorHead({ seed: 961, stache: 'droop', chin: 'tuft' }); W.digHead.position.set(-18.0, F.floor + 0.2, l.c - 1.0); W.digHead.rotation.set(0.2, 1.2, 1.35); dig.add(W.digHead);
    // string grid on pegs, baskets, a ladder, a measuring pole
    const peg = (x, zz) => at(mesh(box(0.04, 0.5, 0.04), sm('#8a6a44')), x, F.floor + 0.25, zz, dig);
    const strM = sm('#f2efe6', 0.6);
    for (const zz of [l.a + 0.2, l.c, l.b - 0.2]) { peg(-21.5, zz); peg(-15.5, zz); at(mesh(box(6, 0.008, 0.008), strM, { cast: false }), -18.5, F.floor + 0.46, zz, dig); }
    for (const x of [-21.5, -18.5, -15.5]) at(mesh(box(0.008, 0.008, l.w - 0.4), strM, { cast: false }), x, F.floor + 0.46, l.c, dig);
    const lad = new THREE.Group(); for (const s of [-1, 1]) at(mesh(box(0.06, 4.2, 0.06), sm('#7a5a3a')), s * 0.25, 2.1, 0, lad); for (let k = 0; k < 9; k++) at(mesh(box(0.5, 0.04, 0.05), sm('#7a5a3a')), 0, 0.3 + k * 0.45, 0, lad);
    lad.position.set(-20.9, F.floor, l.b - 0.45); lad.rotation.x = 0.3; lad.rotation.y = Math.PI / 2; dig.add(lad);
    for (const [x, zz] of [[-15.0, l.c + 1.0], [-15.6, l.c + 1.25]]) { const b = makeBasket('#a88450'); b.position.set(x, F.floor, zz); dig.add(b); }
    const pole = new THREE.Group(); for (let k = 0; k < 4; k++) at(mesh(box(0.04, 0.5, 0.04), sm(k % 2 ? '#c8342c' : '#f2efe6')), 0, 0.25 + k * 0.5, 0, pole); pole.position.set(-16.2, F.floor, l.a + 0.3); pole.rotation.z = 0.1; dig.add(pole);
    W.digTools = { trowel: makeTrowel(), brush: makeBrush() }; dig.add(W.digTools.trowel, W.digTools.brush); }

  // ===== c. 210 BC: the pit being roofed over (timber beams across the corridors, mats, then earth) =====
  { const tm = texMat(TEX.timber, 30, 1, 0.95); const mm = sm('#c8b48a', 1);
    for (const l of lay.filter(l => l.kind !== 'ridge')) { const roofed = at(mesh(box(76, 0.35, l.w + 2.2), tm), -60 + 38, F.ridge + 0.17, l.c, roof210); roofed.receiveShadow = true; roofed.castShadow = true;
      at(mesh(box(56, 0.06, l.w + 2.2), mm, { cast: false }), -60 + 28, F.ridge + 0.38, l.c, roof210); }
    // pits 2 and 3, already covered
    for (const [x, zz, w, d] of [[40, -80, 84, 70], [-40, -52, 22, 18]]) { at(mesh(box(w, 0.4, d), texMat(TEX.timber, w / 4, 1, 0.95)), x, 0.2, zz, roof210); } }

  // ===== the modern hall over Pit 1 =====
  { const span = 76, len = 150, rise = 15, base = 7; const steel = sm('#c9ccd0', 0.5, { metal: 0.5 }), panel = sm('#e6e4de', 0.9), sky = new THREE.MeshStandardMaterial({ color: '#fdf8ea', emissive: '#fff6dc', emissiveIntensity: 0.9, roughness: 1 });
    const arc = th => V(0, base + rise * Math.cos(th), (span / 2) * Math.sin(th));
    const N = 16;
    for (let xi = 0; xi <= 16; xi++) { const x = -72 + xi * 9;
      for (let k = 0; k < N; k++) { const a = arc(-Math.PI / 2 + (k / N) * Math.PI), b = arc(-Math.PI / 2 + ((k + 1) / N) * Math.PI); const mid = a.clone().add(b).multiplyScalar(0.5); const L = a.distanceTo(b);
        const m = at(mesh(box(0.5, 0.9, L + 0.1), steel, { cast: false }), x, mid.y, mid.z, hall); m.lookAt(V(x, b.y, b.z)); }
      for (const s of [-1, 1]) at(mesh(box(0.6, base, 0.6), steel, { cast: false }), x, base / 2, s * span / 2, hall); }
    for (let k = 0; k < N; k++) { const a = arc(-Math.PI / 2 + (k / N) * Math.PI), b = arc(-Math.PI / 2 + ((k + 1) / N) * Math.PI); const mid = a.clone().add(b).multiplyScalar(0.5); const L = a.distanceTo(b);
      const m = at(mesh(box(len, 0.2, L + 0.12), k === 5 || k === 10 ? sky : panel, { cast: false, receive: false }), 0, mid.y + 0.5, mid.z, hall); m.lookAt(V(0, b.y + 0.5, b.z)); m.userData.noAO = true; }
    for (const s of [-1, 1]) at(mesh(box(len, base, 0.4), sm('#d4cfc4', 0.95), { cast: false }), 0, base / 2, s * (span / 2 + 0.3), hall);
    // walkway along the south rim and the east end, with a glass-and-steel railing
    const walk = sm('#b9b2a6', 0.8);
    at(mesh(box(len, 0.3, 6), walk, { cast: false }), 0, 0.15, F.z1 + 5, hall); at(mesh(box(8, 0.3, 64), walk, { cast: false }), F.x1 + 6, 0.15, 0, hall);
    const glass = new THREE.MeshStandardMaterial({ color: '#dfe9ec', transparent: true, opacity: 0.25, roughness: 0.1, metalness: 0.1, depthWrite: false });
    const rail = (x0, z0, x1, z1) => { const L = Math.hypot(x1 - x0, z1 - z0); const g = new THREE.Group(); g.position.set((x0 + x1) / 2, 0.3, (z0 + z1) / 2); g.rotation.y = -Math.atan2(z1 - z0, x1 - x0); hall.add(g);
      at(mesh(box(L, 0.06, 0.08), steel, { cast: false }), 0, 1.05, 0, g); const gl = at(mesh(box(L, 0.95, 0.02), glass, { cast: false }), 0, 0.55, 0, g); gl.userData.noAO = true; for (let k = 0; k <= L / 2; k++) at(mesh(box(0.06, 1.08, 0.06), steel, { cast: false }), -L / 2 + k * 2, 0.54, 0, g); };
    rail(-64, F.z1 + 2.3, F.x1 + 2.3, F.z1 + 2.3); rail(F.x1 + 2.3, F.z1 + 2.3, F.x1 + 2.3, F.z0 - 2.3);
    W.hallFloor = at(mesh(box(len + 20, 0.1, span + 10), sm('#a39d92', 0.9), { cast: false }), 0, -0.04, 0, hall); W.hallFloor.visible = false; }
}

// ================= the Qin workshop, c. 210 BC =================
function buildShop(W, G, texMat) {
  const S = SHOP, R = rng(141);
  const yard = at(mesh(new THREE.PlaneGeometry(60, 60), texMat(TEX.ground, 6, 6, 1, '#e9dcc8'), { cast: false }), S.x, 0.01, S.z, G); yard.rotation.x = -Math.PI / 2; yard.receiveShadow = true;
  const wood = sm('#6e4f36', 0.85), roofM = texMat(TEX.tiles, 6, 2, 0.8);
  // open timber shed: posts, beams, a tiled roof; rammed-earth back wall
  const sx = S.x - 2, sz = S.z - 3;
  for (let i = 0; i < 5; i++) for (const zz of [-3, 3]) at(mesh(cyl(0.14, 0.16, 3.4, 8), wood), sx - 8 + i * 4, 1.7, sz + zz, G);
  for (const zz of [-3, 3]) at(mesh(box(17, 0.3, 0.3), wood), sx, 3.45, sz + zz, G);
  const roof = at(mesh(new THREE.CylinderGeometry(0.01, 5.2, 18, 3, 1), roofM), sx, 4.75, sz, G); roof.rotation.set(Math.PI, 0, Math.PI / 2); roof.scale.set(1, 1, 0.55);
  at(mesh(box(17.5, 3.2, 0.7), texMat(TEX.rammed, 4, 1, 1)), sx, 1.6, sz - 3.6, G);
  // kiln: a brick dome with a glowing mouth and a chimney
  const K = V(S.x + 8.5, 0, S.z - 1.5); W.kiln = K;
  const dome = at(mesh(new THREE.SphereGeometry(2.4, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2), sm('#8e5f42', 0.95, { flat: true })), K.x, 0, K.z, G); dome.castShadow = true;
  at(mesh(cyl(0.45, 0.55, 2.6, 8), sm('#7a4f37', 0.95)), K.x + 0.8, 3.0, K.z - 0.8, G);
  at(mesh(box(1.3, 1.2, 0.5), sm('#2a1a12', 1)), K.x, 0.6, K.z + 2.15, G);
  const fm = mat('#ffb347', { emissive: '#ff7a1e', ei: 2.6 }), fm2 = mat('#ffe08a', { emissive: '#ffcf60', ei: 3 });
  W.kilnFlames = [0, 1, 2, 3].map(k => at(mesh(new THREE.ConeGeometry(0.22 - k * 0.03, 0.7 - k * 0.08, 5), k % 2 ? fm2 : fm, { cast: false }), K.x + (k - 1.5) * 0.22, 0.4, K.z + 2.2, G));
  W.kilnLight = new THREE.PointLight('#ff9a40', 0, 14, 1.5); W.kilnLight.position.set(K.x, 0.9, K.z + 3.0); G.add(W.kilnLight);
  // clay heap, water jars, moulds
  const ch = at(mesh(new THREE.IcosahedronGeometry(1.4, 1), sm('#a07a5a', 1, { flat: true })), S.x - 9, 0.2, S.z + 2.5, G); ch.scale.set(1.3, 0.55, 1.1);
  for (const [x, zz] of [[-6.5, 3.8], [-6.0, 4.6]]) at(mesh(cyl(0.3, 0.22, 0.7, 10), sm('#6b4a36', 0.8)), S.x + x, 0.35, S.z + zz, G);
  W.moulds = []; for (let i = 0; i < 4; i++) { const m = new THREE.Group(); at(mesh(box(0.5, 0.18, 0.5), sm('#9a7458', 0.95)), 0, 0.09, 0, m); at(mesh(box(0.34, 0.06, 0.38), sm('#6e5240', 1)), 0, 0.17, 0, m); m.position.set(sx - 6.5 + i * 0.7, 0.75, sz - 2.4); G.add(m); W.moulds.push(m); }
  at(mesh(box(3.4, 0.08, 0.9), wood), sx - 5.4, 0.72, sz - 2.4, G); for (const dx of [-1.5, 1.5]) at(mesh(box(0.1, 0.7, 0.8), wood), sx - 5.4 + dx, 0.35, sz - 2.4, G);
  // finished figures: some still bare clay, the rest painted (they were all painted originally)
  const PAINT = [
    { skin: '#e9b9a0', robe: '#a8352c', robe2: '#3f7a4a', pants: '#2f5f9a', scarf: '#e1d2a6' },
    { skin: '#e4b298', robe: '#3f6f9a', robe2: '#8a3a6a', pants: '#3f7a4a', scarf: '#c9453a' },
    { skin: '#ebbfa6', robe: '#6a4a8a', robe2: '#b0472f', pants: '#2c5a86', scarf: '#e6d6a8' },
    { skin: '#e2ae93', robe: '#3c7a52', robe2: '#a8352c', pants: '#6a4a8a', scarf: '#d9c9a0' },
  ];
  W.shopWarriors = [];
  for (let i = 0; i < 9; i++) { const painted = i >= 3; const m = warriorMesh({ seed: 1200 + i, lod: 'mid', armor: i % 3 === 1 ? 'robe' : 'plates', paint: painted ? PAINT[i % 4] : null, pose: i % 2 ? 'sides' : 'spear' });
    m.position.set(S.x - 6.2 + i * 1.3, 0, S.z + 2.6 - (i % 2) * 0.25); m.rotation.y = -0.15; G.add(m); W.shopWarriors.push(m); }
  // the figure being finished: on a low platform, head not yet attached
  at(mesh(box(1.3, 0.4, 1.3), wood), sx - 1.6, 0.2, sz - 0.4, G);
  W.workFigure = warriorMesh({ seed: 1300, lod: 'hero', armor: 'plates', hair: 'knotR', stache: 'up', chin: 'tuft' }); W.workFigure.position.set(sx - 1.6, 0.4, sz - 0.4); W.workFigure.rotation.y = 0.5; G.add(W.workFigure);
  W.workHead = warriorHead({ seed: 1301, stache: 'full', chin: 'goatee', hair: 'braid' }); W.workHead.position.set(sx - 5.0, 0.98, sz - 2.4); W.workHead.rotation.y = 0.4; G.add(W.workHead);
  W.paintPot = at(mesh(cyl(0.12, 0.1, 0.16, 10), sm('#4a3a2c', 0.7)), S.x - 0.3, 0.08, S.z + 3.5, G);
  at(mesh(cyl(0.1, 0.1, 0.02, 10), mat('#b8342a', { rough: 0.4 })), S.x - 0.3, 0.165, S.z + 3.5, G);
  W.paintBrush = makeBrush(); G.add(W.paintBrush);
  W.shopTool = makeTrowel(); G.add(W.shopTool);
}

// ================= the tomb mound and the enclosure =================
function buildTomb(W, G, texMat) {
  const M = MOUND, R = rng(161);
  const tier = (w0, w1, h, y, col) => { const g = new THREE.CylinderGeometry(w1 / Math.SQRT2, w0 / Math.SQRT2, h, 4, 1); g.rotateY(Math.PI / 4); const m = at(mesh(g, sm(col, 1, { flat: true })), M.x, y + h / 2, M.z, G); m.receiveShadow = true; m.castShadow = true; return m; };
  tier(350, 300, 34, 0, '#b9976c'); tier(290, 220, 30, 34, '#b49268'); tier(210, 120, 28, 64, '#ae8d63');
  // grass on the slopes
  // enclosure walls: inner and outer rectangles of rammed earth, with gateways on the east
  const wallM = texMat(TEX.rammed, 60, 1, 1);
  const rect = (cx, cz, wx, wz, h, th) => { for (const [x, zz, w, d] of [[cx, cz - wz / 2, wx, th], [cx, cz + wz / 2, wx, th]]) at(mesh(box(w, h, d), wallM), x, h / 2, zz, G);
    for (const s of [-1, 1]) for (const half of [-1, 1]) { const len = (wz - 60) / 2; at(mesh(box(th, h, len), wallM), cx + s * wx / 2, h / 2, cz + half * (30 + len / 2), G); } };
  rect(M.x + 40, M.z - 380, 580, 1355, 8, 8); rect(M.x + 40, M.z - 380, 940, 2165, 7, 8);
  // gate towers by the east gates
  for (const s of [-1, 1]) for (const [x, zz] of [[M.x + 40 + 290, M.z - 380], [M.x + 40 + 470, M.z - 380]]) at(mesh(box(14, 14, 14), wallM), x, 7, zz + s * 40, G);
}

// Sets for "The Republic of Molossia": Kevin Baugh's micronation on a small plot of high desert near Dayton, Nevada
// (sagebrush flats under the bare brown hills of the Virginia Range). Built from the publicly described features:
// a welcome sign at the border, a customs station, a flagpole with the blue-white-green flag, Government House,
// an information board for visitors, a small garden railroad, the president's house. Simplified and not to scale.
// Also: the president's office (an interior set), a Berlin street on the night of 2-3 October 1990, and a West German
// forest at night in 1983 (the flashback).
//   The compound is centred on the origin; the border (the fence along the plot's front) is z = 20, the county road
//   z = 28, Nevada beyond. Rule against flicker: no two surfaces share a plane while facing the same way.
import { THREE, mesh, box, cyl, at, rng, V } from './engine.js';
import { sm, makeFlagpole, makeTrack, makeLoco, makeGrill, makePicnicTable, makeBunting, makeMailbox, makeDesk, makeChair, makePhone, makeNameplate, makeFlagStand, makeWallMap } from './props.js';

export const S = {}, TEX = {};
export const ROAD_Z = 28, BORDER_Z = 20, GATE_W = 4;
export const FLAGPOLE = V(0, 0, 9), GOV = V(-9, 0, 4), HOUSE = V(11, 0, -4), CUSTOMS = V(3.6, 0, 17.4), SIGN = V(-5.2, 0, 21.4), MARKER = V(2.9, 0, 20.9);
export const MAILBOX = V(7.5, 0, 23.1), INFO = V(-4, 0, 12.5), TRACK_Z = 15.5, BBQ = V(10, 0, 10);
export const OFFICE = V(3000, 0, 0), BERLIN = V(6000, 0, 0), FOREST = V(-4000, 0, 0);

function canvasTex(w, h, draw, rep = [1, 1]) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
const rep = (t, x, y) => { const c = t.clone(); c.repeat.set(x, y); c.needsUpdate = true; return c; };
const texMat = (t, rough = 0.9, extra = {}) => new THREE.MeshStandardMaterial({ map: t, roughness: rough, ...extra });
const speck = (g, w, h, n, cols, r, smin = 1, smax = 3) => { for (let i = 0; i < n; i++) { g.fillStyle = cols[Math.floor(r() * cols.length)]; const s = smin + r() * (smax - smin); g.fillRect(r() * w, r() * h, s, s); } };
const instanced = (geo, material, mats, { cast = true, receive = true } = {}) => { const m = new THREE.InstancedMesh(geo, material, mats.length); mats.forEach((M, i) => m.setMatrixAt(i, M)); m.castShadow = cast; m.receiveShadow = receive; m.instanceMatrix.needsUpdate = true; m.computeBoundingSphere(); return m; };
const TRS = (x, y, z, ry = 0, sx = 1, sy = sx, sz = sx) => new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, ry, 0)), V(sx, sy, sz));
// a box whose +z face carries a texture (signs, boards): the text is the face itself, so nothing sits on top of it
const faceBox = (w, h, d, tex, side = '#e8e4da', back = null) => { const s = sm(side, 0.8); const m = new THREE.Mesh(box(w, h, d), [s, s, s, s, texMat(tex, 0.7), back ? texMat(back, 0.7) : s]); m.castShadow = m.receiveShadow = true; return m; };
const signTex = (w, h, draw) => canvasTex(w, h, draw);

function makeTextures() {
  const r = rng(1977);
  TEX.sand = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#c6a57a'; g.fillRect(0, 0, w, h); speck(g, w, h, 3800, ['rgba(120,92,60,0.18)', 'rgba(230,210,180,0.22)', 'rgba(90,80,70,0.12)'], r, 1, 3); }, [700, 700]);
  TEX.gravel = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#b4a08a'; g.fillRect(0, 0, w, h); speck(g, w, h, 5000, ['rgba(80,70,60,0.3)', 'rgba(230,220,206,0.3)', 'rgba(150,120,96,0.3)'], r, 1, 3); }, [12, 10]);
  TEX.asphalt = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#4a4a4c'; g.fillRect(0, 0, w, h); speck(g, w, h, 4000, ['rgba(20,20,22,0.35)', 'rgba(140,140,144,0.2)'], r, 1, 3); }, [300, 1]);
  TEX.siding = canvasTex(128, 128, (g, w, h) => { for (let y = 0; y < h; y += 16) { g.fillStyle = '#e6dcc6'; g.fillRect(0, y, w, 16); g.fillStyle = 'rgba(80,60,40,0.22)'; g.fillRect(0, y + 14, w, 2); } }, [4, 2]);
  TEX.boards = canvasTex(128, 128, (g, w, h) => { for (let x = 0; x < w; x += 16) { const v = r(); g.fillStyle = `rgb(${150 + v * 30},${118 + v * 22},${84 + v * 16})`; g.fillRect(x, 0, 15, h); g.fillStyle = 'rgba(30,20,10,0.5)'; g.fillRect(x + 15, 0, 1, h); } }, [3, 1]);
  TEX.shingle = canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#5a4a40'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 12) { g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(0, y, w, 2); for (let x = (y / 12) % 2 * 10; x < w; x += 20) g.fillRect(x, y, 1, 12); } speck(g, w, h, 300, ['rgba(255,255,255,0.06)'], r); }, [6, 3]);
  TEX.floorWood = canvasTex(256, 256, (g, w, h) => { for (let y = 0; y < h; y += 20) { const v = r(); g.fillStyle = `rgb(${120 + v * 24},${84 + v * 18},${52 + v * 12})`; g.fillRect(0, y, w, 19); g.fillStyle = 'rgba(20,10,5,0.5)'; g.fillRect(0, y + 19, w, 1); } }, [3, 3]);
  TEX.plaster = canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#e8e0cc'; g.fillRect(0, 0, w, h); speck(g, w, h, 600, ['rgba(120,100,70,0.06)'], r, 1, 4); }, [3, 2]);
  TEX.panel = canvasTex(256, 256, (g, w, h) => { // East German prefab panel block (Plattenbau): a grid of windows, some lit
    g.fillStyle = '#9a968c'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 64) { g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(0, y, w, 2); }
    for (let y = 0; y < h; y += 64) for (let x = 0; x < w; x += 64) { const lit = r() < 0.4; g.fillStyle = lit ? '#f2c878' : '#2a2e36'; g.fillRect(x + 14, y + 18, 36, 30); g.fillStyle = 'rgba(0,0,0,0.4)'; g.fillRect(x + 31, y + 18, 2, 30); } }, [8, 2]);
  TEX.forest = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#2e3624'; g.fillRect(0, 0, w, h); speck(g, w, h, 4000, ['rgba(90,70,40,0.25)', 'rgba(20,26,14,0.4)', 'rgba(110,120,70,0.15)'], r, 1, 4); }, [200, 200]);
  TEX.cobble = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#4a4a4e'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 16) for (let x = (y / 16) % 2 * 8; x < w; x += 16) { g.fillStyle = `rgba(${90 + r() * 30},${90 + r() * 30},${96 + r() * 30},0.8)`; g.fillRect(x + 1, y + 1, 14, 14); } }, [60, 6]);
}

// a simple building: walls (boxes that meet without sharing faces), a gable roof along x, a door and windows on the front (+z)
function building(parent, pos, { w, d, h, wallTex, roofTex, pitch = 0.42, door = null, wins = [], ry = 0, overhang = 0.35, trim = '#f4f0e6', base = 0.25 }) {
  const g = at(new THREE.Group(), pos.x, pos.y, pos.z, parent); g.rotation.y = ry;
  const wm = texMat(rep(wallTex, w / 2.5, h / 2.5), 0.85), rm = texMat(rep(roofTex, w / 2, 2), 0.8), tm = sm(trim, 0.7);
  at(mesh(box(w + 0.3, base, d + 0.3), sm('#8a8680', 0.9)), 0, base / 2, 0, g);                         // concrete footing
  const W = (bw, bh, bd, x, y, z) => at(mesh(box(bw, bh, bd), wm), x, base + y, z, g);
  W(w, h, 0.2, 0, h / 2, -d / 2 + 0.1);                                                   // back wall: full width
  for (const s of [-1, 1]) W(0.2, h, d - 0.4, s * (w / 2 - 0.1), h / 2, 0);                // side walls between back and front
  // front wall with a door opening: pieces left and right of the door and a lintel above it
  const dx = door ? door[0] : 0, dw = door ? door[1] : 0, dh = door ? door[2] : 0;
  if (door) { const a = dx - dw / 2, b = dx + dw / 2; W(a + w / 2, h, 0.2, (-w / 2 + a) / 2, h / 2, d / 2 - 0.1); W(w / 2 - b, h, 0.2, (b + w / 2) / 2, h / 2, d / 2 - 0.1); W(dw, h - dh, 0.2, dx, dh + (h - dh) / 2, d / 2 - 0.1);
    const dm = at(mesh(box(dw - 0.02, dh - 0.01, 0.06), sm('#6a4a2e', 0.7)), dx, base + (dh - 0.01) / 2, d / 2 - 0.12, g); g.userData.door = dm;
    at(mesh(box(0.06, 0.06, 0.06), sm('#c8a040', 0.3, { metal: 0.8 })), dx + dw / 2 - 0.14, base + 1.0, d / 2 - 0.06, g); }
  else W(w, h, 0.2, 0, h / 2, d / 2 - 0.1);
  // windows: a dark pane 1 cm proud of the wall face, a frame 2.5 cm proud, a sill
  for (const [wx, wy, ww, wh2, face = 1] of wins) { const z = face * d / 2, sx = face; const grp = at(new THREE.Group(), wx, base + wy, z, g); grp.rotation.y = face > 0 ? 0 : Math.PI;
    at(mesh(box(ww, wh2, 0.02), sm('#24303c', 0.15, { metal: 0.3 }), { cast: false }), 0, 0, 0.0, grp);
    for (const sy of [-1, 1]) at(mesh(box(ww + 0.14, 0.06, 0.05), tm), 0, sy * (wh2 / 2 + 0.03), 0.0, grp);
    for (const sx2 of [-1, 1]) at(mesh(box(0.06, wh2 + 0.003, 0.044), tm), sx2 * (ww / 2 + 0.03), 0, 0.0, grp);
    at(mesh(box(0.04, wh2 - 0.012, 0.035), tm), 0, 0, 0.0, grp); void sx; }
  // gable ends and the roof
  const rh = Math.tan(pitch) * d / 2;
  const tri = new THREE.Shape([new THREE.Vector2(-d / 2, 0), new THREE.Vector2(d / 2, 0), new THREE.Vector2(0, rh)]);
  for (const s of [-1, 1]) { const gg = new THREE.ExtrudeGeometry(tri, { depth: 0.2, bevelEnabled: false }); gg.rotateY(Math.PI / 2); at(mesh(gg, wm), s < 0 ? -w / 2 : w / 2 - 0.2, base + h, 0, g); }
  const rl = (d / 2) / Math.cos(pitch) + overhang;
  const cp = Math.cos(pitch), sp = Math.sin(pitch);
  for (const s of [-1, 1]) { const m = new THREE.Mesh(box(w + 2 * overhang + (s > 0 ? 0.02 : 0), 0.12, rl), [rm, rm, rm, sm('#4a3e36', 0.8), rm, rm]); m.castShadow = m.receiveShadow = true;
    // the slab's underside runs from the ridge down the gable's slope (3 mm above it) and past the eave by the overhang
    m.position.set(0, base + h + rh - sp * rl / 2 + cp * 0.063, s * (cp * rl / 2 + sp * 0.063)); m.rotation.x = s * pitch; g.add(m); }
  return g;
}

export function buildSets(scene, { wallTex } = {}) {
  makeTextures();
  const root = new THREE.Group(); scene.add(root); S.root = root; S.slots = {};
  const r = rng(26);
  // ---------------- the desert ----------------
  at(mesh(new THREE.PlaneGeometry(3000, 3000, 60, 60).rotateX(-Math.PI / 2), texMat(TEX.sand, 0.95), { cast: false }), 0, 0, 0, root);   // subdivided: one huge triangle pair rasterizes badly near the camera
  // the compound's gravel yard (1.5 cm above the sand)
  at(mesh(new THREE.PlaneGeometry(52, 34).rotateX(-Math.PI / 2), texMat(rep(TEX.gravel, 13, 9), 0.95), { cast: false }), 0, 0.015, 2.5, root);
  // the county road (asphalt, top 4 cm above the sand) and its markings, and a gravel driveway to the gate
  // the road and its edge lines are built in 50 m lengths (very long single boxes rasterize with stray lines near the camera)
  const roadM = texMat(rep(TEX.asphalt, 5, 1), 0.85), edgeM = sm('#e8e8e0', 0.6), dashM = sm('#e8d070', 0.6);
  for (let x = -1500; x < 1500; x += 50) { at(mesh(box(50, 0.04, 7), roadM, { cast: false }), x + 25, 0.02, ROAD_Z, root); for (const s of [-1, 1]) at(mesh(box(50, 0.008, 0.12), edgeM, { cast: false }), x + 25, 0.044, ROAD_Z + s * 3.2, root); }
  for (let x = -1500; x < 1500; x += 10) at(mesh(box(3, 0.008, 0.12), dashM, { cast: false }), x, 0.044, ROAD_Z, root);
  at(mesh(new THREE.PlaneGeometry(4.6, ROAD_Z - 3.5 - BORDER_Z + 0.01).rotateX(-Math.PI / 2), texMat(rep(TEX.gravel, 1.2, 1.2), 0.95), { cast: false }), 0, 0.022, (ROAD_Z - 3.5 + BORDER_Z) / 2, root);
  // the hills of the Virginia Range and the Pine Nut Mountains: low-poly brown ridges in a ring
  const hillGeo = (seed, segs = 10) => { const geo = new THREE.ConeGeometry(1, 1, segs, 4).toNonIndexed(); geo.translate(0, 0.5, 0); const p = geo.attributes.position, rr = rng(seed), J = {};
    const cols = []; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = `${Math.round(x * 1000)},${Math.round(y * 1000)},${Math.round(z * 1000)}`; J[k] ??= [rr() - 0.5, rr() - 0.5, rr() - 0.5];
      const j = J[k], e = y > 0.99 ? 0 : 0.22; p.setXYZ(i, x + j[0] * e, y > 0.01 && y < 0.99 ? y + j[1] * 0.12 : y, z + j[2] * e); }
    geo.computeVertexNormals(); for (let i = 0; i < p.count; i++) { const y = p.getY(i), c = new THREE.Color('#9a7c5c').lerp(new THREE.Color('#6e5a48'), Math.min(1, y * 1.2)); if (y < 0.18) c.lerp(new THREE.Color('#b49674'), 0.5); cols.push(c.r, c.g, c.b); }
    geo.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3)); return geo; };
  const hillM = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.95, vertexColors: true, flatShading: true });
  const hills = []; for (let i = 0; i < 70; i++) { const a = r() * Math.PI * 2, d = 380 + r() * 900, ry = r() * 6.28, rad = 90 + r() * 220, hh = 50 + r() * 260 * (d / 1300); hills.push(TRS(Math.sin(a) * d, -3, Math.cos(a) * d, ry, rad, hh, rad * (0.6 + r() * 0.6))); }
  for (let k = 0; k < 4; k++) root.add(instanced(hillGeo(30 + k), hillM, hills.filter((_, i) => i % 4 === k), { cast: false }));
  // sagebrush and rabbitbrush: small grey-green clumps everywhere except the yard, the road and the drive
  const clearAt = (x, z) => (x > -22 && x < -6 && z > 32.5 && z < 39.8) || (Math.abs(x) < 27 && z > -15 && z < 20.4) || (Math.abs(x) < 14 && z > 19 && z < 25) || Math.abs(z - ROAD_Z) < 4.6 || (Math.abs(x) < 3.5 && z > 19 && z < 25) || Math.hypot(x - SIGN.x, z - SIGN.z) < 2.5 || Math.hypot(x - MAILBOX.x, z - MAILBOX.z) < 1.6 || Math.hypot(x - MARKER.x, z - MARKER.z) < 1.4;
  const sage = [], rab = []; for (let i = 0; i < 40000 && sage.length + rab.length < 9000; i++) { const d = Math.pow(r(), 1.6) * 360, a = r() * 6.28, x = Math.sin(a) * d, z = Math.cos(a) * d; if (clearAt(x, z)) continue; const s = 0.4 + r() * 0.55;
    (r() < 0.8 ? sage : rab).push(TRS(x, 0, z, r() * 6.28, s * (0.9 + r() * 0.4), s * 0.75, s)); }
  const sageGeo = new THREE.IcosahedronGeometry(0.6, 0); sageGeo.translate(0, 0.38, 0);
  root.add(instanced(sageGeo, new THREE.MeshStandardMaterial({ color: '#8a9478', roughness: 0.95, flatShading: true }), sage), instanced(sageGeo, new THREE.MeshStandardMaterial({ color: '#a8a066', roughness: 0.95, flatShading: true }), rab));
  // a few distant ranch houses and power poles along the road
  for (const [x, z, ry] of [[-160, 70, 0.2], [210, 90, -0.4], [-320, -120, 1.1], [380, -60, 0.6]]) building(root, V(x, 0, z), { w: 12, d: 9, h: 2.8, wallTex: TEX.siding, roofTex: TEX.shingle, ry, wins: [[-3, 1.5, 1.4, 1.0], [3, 1.5, 1.4, 1.0]], door: [0, 1.0, 2.1] });
  const poleM = sm('#5a4a3a', 0.9); for (let x = -700; x < 700; x += 48) { at(mesh(cyl(0.13, 0.17, 10, 6), poleM), x + 21, 5, ROAD_Z + 6.5, root); at(mesh(box(2.2, 0.13, 0.13), poleM), x + 21, 9.4, ROAD_Z + 6.5, root); }

  // ---------------- the border: a wire fence along the plot's front and sides, with an open gate ----------------
  const postM = sm('#6a5442', 0.9), wireM = sm('#6a6a6a', 0.5, { metal: 0.6 });
  const fenceLine = (a, b) => { const L = a.distanceTo(b), n = Math.max(1, Math.round(L / 3)); for (let i = 0; i <= n; i++) at(mesh(box(0.1, 1.3, 0.1), postM), ...a.clone().lerp(b, i / n).add(V(0, 0.65, 0)).toArray(), root);
    for (const y of [0.55, 0.85, 1.15]) { const m = at(mesh(box(L, 0.012, 0.012), wireM, { cast: false }), (a.x + b.x) / 2, y, (a.z + b.z) / 2, root); m.rotation.y = -Math.atan2(b.z - a.z, b.x - a.x); m.userData.noClip = true; } };
  fenceLine(V(-26, 0, BORDER_Z), V(-GATE_W / 2 - 0.2, 0, BORDER_Z)); fenceLine(V(GATE_W / 2 + 0.2, 0, BORDER_Z), V(26, 0, BORDER_Z));
  for (const s of [-1, 1]) fenceLine(V(s * 26, 0, BORDER_Z - 1), V(s * 26, 0, -14));
  for (const s of [-1, 1]) at(mesh(box(0.2, 1.8, 0.2), sm('#f0ece2', 0.7)), s * (GATE_W / 2 + 0.05), 0.9, BORDER_Z, root);   // gate posts
  // the welcome sign facing the road: blue, white and green bands and the country's name
  const welcomeT = signTex(512, 230, (g, w, h) => { g.fillStyle = '#f4f0e4'; g.fillRect(0, 0, w, h); g.fillStyle = '#2a5aa8'; g.fillRect(0, 0, w, 30); g.fillStyle = '#2e8a3e'; g.fillRect(0, h - 30, w, 30);
    g.fillStyle = '#1e2a4a'; g.textAlign = 'center'; g.font = '700 30px Rubik'; g.fillText('WELCOME TO THE', w / 2, 76); g.font = '800 52px "Playfair Display"'; g.fillText('REPUBLIC OF', w / 2, 132); g.font = '800 58px "Playfair Display"'; g.fillStyle = '#b8241c'; g.fillText('MOLOSSIA', w / 2, 188); });
  const sg = at(new THREE.Group(), SIGN.x, 0, SIGN.z, root); S.sign = sg;
  at(faceBox(2.6, 1.17, 0.08, welcomeT, '#e8e4da'), 0, 2.45, 0, sg); for (const s of [-1, 1]) at(mesh(box(0.14, 3.1, 0.12), postM), s * 1.0, 1.55, -0.11, sg);
  // the border marker: a small white post, MOLOSSIA on the inside face, NEVADA (U.S.A.) on the road side
  const mk = (a, b) => signTex(128, 256, (g, w, h) => { g.fillStyle = '#f2f0ea'; g.fillRect(0, 0, w, h); g.fillStyle = '#1e2a4a'; g.textAlign = 'center'; g.save(); g.translate(w / 2 + 12, h / 2); g.rotate(-Math.PI / 2); g.font = '700 30px Rubik'; g.fillText(a, 0, 0); g.font = '500 18px Rubik'; g.fillText(b, 0, -36); g.restore(); });
  const mkG = at(new THREE.Group(), MARKER.x, 0, MARKER.z, root); S.marker = mkG;
  at(faceBox(0.3, 1.1, 0.3, mk('NEVADA', 'U.S.A.'), '#f2f0ea', mk('MOLOSSIA', 'REPUBLIC OF')), 0, 0.55, 0, mkG); at(mesh(box(0.34, 0.08, 0.34), sm('#f2f0ea', 0.7)), 0, 1.14, 0, mkG);
  // the customs station: a small booth just inside the gate with a window and a sign
  const cs = at(new THREE.Group(), CUSTOMS.x, 0, CUSTOMS.z, root); cs.rotation.y = -Math.PI / 2; S.customs = cs;
  const boothM = sm('#f2efe6', 0.8);
  at(mesh(box(1.8, 0.1, 1.6), sm('#8a8680', 0.9)), 0, 0.05, 0, cs);
  at(mesh(box(1.8, 2.3, 0.1), boothM), 0, 1.25, -0.75, cs); for (const s of [-1, 1]) at(mesh(box(0.1, 2.3, 1.4), boothM), s * 0.85, 1.25, 0, cs);
  at(mesh(box(1.8, 1.0, 0.1), boothM), 0, 0.6, 0.75, cs); at(mesh(box(1.8, 0.3, 0.1), boothM), 0, 2.25, 0.75, cs);   // a counter below the open window, a header above
  at(mesh(box(1.9, 0.06, 1.75), sm('#2a5aa8', 0.6)), 0, 2.43, 0, cs);
  at(mesh(box(1.9, 0.05, 0.3), sm('#6a5040', 0.7)), 0, 1.125, 0.88, cs);   // the counter shelf (its top 2.5 cm above the wall top)
  const custT = signTex(256, 48, (g, w, h) => { g.fillStyle = '#2e8a3e'; g.fillRect(0, 0, w, h); g.fillStyle = '#f4f0e4'; g.textAlign = 'center'; g.font = '700 30px Rubik'; g.fillText('CUSTOMS', w / 2, 35); });
  at(faceBox(1.2, 0.24, 0.04, custT, '#2e8a3e'), 0, 2.2, 0.82, cs);
  // ---------------- the flagpole on the parade ground ----------------
  S.pole = makeFlagpole('mol', 7.5, 1.9, 1.15); S.pole.position.copy(FLAGPOLE); root.add(S.pole);
  at(mesh(new THREE.CylinderGeometry(2.0, 2.0, 0.06, 24), sm('#b8b0a4', 0.9), { cast: false }), FLAGPOLE.x, 0.03, FLAGPOLE.z, root);   // a round pad around it (top 6 cm)
  S.pole.position.y = 0.06;
  // ---------------- Government House ----------------
  S.gov = building(root, GOV, { w: 6, d: 4.4, h: 2.6, wallTex: TEX.boards, roofTex: TEX.shingle, door: [0, 1.0, 2.1], wins: [[-1.9, 1.5, 1.0, 0.8], [1.9, 1.5, 1.0, 0.8]], pitch: 0.38 });
  const govT = signTex(512, 64, (g, w, h) => { g.fillStyle = '#1e2a4a'; g.fillRect(0, 0, w, h); g.strokeStyle = '#c8a040'; g.lineWidth = 3; g.strokeRect(4, 4, w - 8, h - 8); g.fillStyle = '#f0d070'; g.textAlign = 'center'; g.font = '700 34px "Playfair Display"'; g.fillText('GOVERNMENT HOUSE', w / 2, 44); });
  at(faceBox(2.6, 0.32, 0.05, govT, '#1e2a4a'), GOV.x, 0.25 + 2.3, GOV.z + 2.2 + 0.025 + 0.002, root);
  // ---------------- the president's house ----------------
  S.house = building(root, HOUSE, { w: 11, d: 8, h: 2.7, wallTex: TEX.siding, roofTex: TEX.shingle, door: [-1.5, 1.0, 2.1], wins: [[-4, 1.5, 1.6, 1.0], [2, 1.5, 1.6, 1.0], [4.2, 1.5, 1.0, 1.0]] });
  // ---------------- the information board ----------------
  const infoT = signTex(512, 300, (g, w, h) => { g.fillStyle = '#2a3a2a'; g.fillRect(0, 0, w, h); g.fillStyle = '#f4f0e4'; g.fillRect(12, 12, w - 24, h - 24);
    [['#2a5aa8', 0], ['#f4f0e4', 1], ['#2e8a3e', 2]].forEach(([c, i]) => { g.fillStyle = c; g.fillRect(28, 30 + i * 22, 100, 22); }); g.strokeStyle = '#888'; g.strokeRect(28, 30, 100, 66);
    g.fillStyle = '#1e2a4a'; g.font = '700 30px Rubik'; g.fillText('REPUBLIC OF MOLOSSIA', 146, 62); g.font = '500 20px Rubik'; g.fillText('VISITOR INFORMATION', 146, 90);
    g.fillStyle = 'rgba(40,40,50,0.55)'; for (let y = 124; y < 270; y += 18) g.fillRect(30, y, 180 + ((y * 37) % 230), 7); });
  const ib = at(new THREE.Group(), INFO.x, 0, INFO.z, root); ib.rotation.y = Math.PI - 0.5; S.info = ib;
  at(faceBox(1.9, 1.12, 0.07, infoT, '#5a4434'), 0, 1.45, 0, ib); for (const s of [-1, 1]) at(mesh(box(0.12, 2.32, 0.12), postM), s * 0.85, 1.16, -0.1, ib);
  const ibr = at(mesh(box(2.3, 0.06, 0.6), sm('#4a3e36', 0.8)), 0, 2.3, 0.04, ib); ibr.rotation.x = 0.25;
  // ---------------- the garden railroad ----------------
  S.track = makeTrack(18); S.track.position.set(-11, 0.015, TRACK_Z); root.add(S.track);
  S.loco = makeLoco(); S.loco.position.set(-14, 0.015, TRACK_Z); root.add(S.loco);
  // ---------------- the barbecue corner ----------------
  S.grill = makeGrill(); S.grill.position.copy(BBQ); root.add(S.grill);
  S.table = makePicnicTable(); S.table.position.copy(BBQ).add(V(3.2, 0, 0.6)); root.add(S.table);
  for (const p of [V(BBQ.x - 1.6, 0, BBQ.z - 1.8), V(BBQ.x + 6.6, 0, BBQ.z - 1.8)]) at(mesh(cyl(0.05, 0.05, 2.8, 6), postM), p.x, 1.4, p.z, root);
  S.bunting = makeBunting(V(BBQ.x - 1.6, 2.7, BBQ.z - 1.8), V(BBQ.x + 6.6, 2.7, BBQ.z - 1.8), 18, 0.4); root.add(S.bunting);
  // ---------------- the United States side: a rural mailbox by the road ----------------
  S.mailbox = makeMailbox(); S.mailbox.position.copy(MAILBOX); root.add(S.mailbox);

  buildOffice(root, wallTex); buildBerlin(root); buildForest(root);
}

// the president's office inside Government House (built apart from the compound so the camera can sit inside it):
// 6 x 5 m, 2.8 m high, the door wall (+z) left open for the camera. A desk facing the door, flags, the wall map.
function buildOffice(scene, wallTex) {
  const g = at(new THREE.Group(), OFFICE.x, OFFICE.y, OFFICE.z, scene); S.office = g; S.officeRoot = g;
  const W2 = 3, D2 = 2.5, H = 2.8, wm = texMat(rep(TEX.plaster, 2, 1), 0.9);
  at(mesh(box(W2 * 2 + 0.4, 0.2, D2 * 2 + 4), texMat(rep(TEX.floorWood, 3, 4), 0.7), { cast: false }), 0, -0.1, 1.5, g);   // floor (top y 0), runs out under the camera
  at(mesh(box(W2 * 2 + 0.4, 0.2, D2 * 2 + 0.2), sm('#efe8da', 0.9), { cast: false }), 0, H + 0.1, -0.1, g);             // ceiling (underside y H)
  at(mesh(box(W2 * 2 + 0.4, H, 0.2), wm), 0, H / 2, -D2 - 0.1, g);                                                        // back wall (face z -2.5)
  for (const s of [-1, 1]) at(mesh(box(0.2, H, D2 * 2), wm), s * (W2 + 0.1), H / 2, 0, g);                               // side walls (faces x +-3)
  at(mesh(box(W2 * 2, 0.12, 0.03), sm('#6a4a2e', 0.7)), 0, 0.06, -D2 + 0.015, g);                                         // skirting board
  for (const s of [-1, 1]) at(mesh(box(0.03, 0.12, D2 * 2 - 0.06), sm('#6a4a2e', 0.7)), s * (W2 - 0.015), 0.06, 0, g);
  // a window in the left wall with daylight behind it
  const win = at(new THREE.Group(), -W2 + 0.005, 1.55, 0.4, g); win.rotation.y = Math.PI / 2;
  at(mesh(box(1.3, 1.0, 0.02), new THREE.MeshStandardMaterial({ color: '#dfe8f0', emissive: '#e8eef4', emissiveIntensity: 0.9 }), { cast: false }), 0, 0, 0.015, win);
  for (let i = 0; i < 9; i++) at(mesh(box(1.28, 0.04, 0.012), sm('#efe8d8', 0.6), { cast: false }), 0, -0.48 + i * 0.12, 0.05, win);   // blinds
  for (const [w, h, x, y] of [[1.46, 0.08, 0, 0.54], [1.46, 0.08, 0, -0.54], [0.08, 1.0, 0.69, 0], [0.08, 1.0, -0.69, 0]]) at(mesh(box(w, h, 0.05), sm('#f4f0e6', 0.6)), x, y, 0.03, win);
  // the wall map of the world (Molossia and East Germany marked) on the back wall
  S.wallMap = makeWallMap(wallTex, 1.9, 1.108); S.wallMap.position.set(-0.1, 1.72, -D2); g.add(S.wallMap);
  // a filing cabinet, a bookcase
  const cab = at(new THREE.Group(), 2.55, 0, -2.15, g); at(mesh(box(0.6, 1.3, 0.6), sm('#7a8086', 0.5, { metal: 0.4 })), 0, 0.65, 0, cab); for (const y of [0.32, 0.72, 1.1]) at(mesh(box(0.5, 0.3, 0.02), sm('#8a9096', 0.5, { metal: 0.4 })), 0, y, 0.31, cab);
  const bk = at(new THREE.Group(), -2.65, 0, -1.4, g); bk.rotation.y = Math.PI / 2; at(mesh(box(1.4, 2.0, 0.08), sm('#5a3e26', 0.7)), 0, 1.0, -0.19, bk);
  for (const s of [-1, 1]) at(mesh(box(0.06, 2.0, 0.3), sm('#5a3e26', 0.7)), s * 0.67, 1.0, 0, bk);
  const br = rng(9); for (const y of [0.05, 0.5, 0.95, 1.4]) { at(mesh(box(1.28, 0.04, 0.3), sm('#5a3e26', 0.7)), 0, y + 0.02, 0, bk); let x = -0.6; while (x < 0.58) { const bw = 0.04 + br() * 0.05, bh = 0.26 + br() * 0.1; if (x + bw > 0.62) break; at(mesh(box(bw - 0.006, bh, 0.22), sm(['#8a2a22', '#2a4a6a', '#3a5a3a', '#c8b48a', '#4a3a5a'][Math.floor(br() * 5)], 0.8)), x + bw / 2, y + 0.04 + bh / 2, 0.01, bk); x += bw; } }
  // the desk, the chair behind it, phone, nameplate, papers, flags at either side
  S.desk = makeDesk(); S.desk.position.set(0.3, 0, -0.9); S.desk.rotation.y = Math.PI; g.add(S.desk);
  S.chair = makeChair(); S.chair.position.set(0.3, 0, -1.85); g.add(S.chair);
  S.phone = makePhone(); S.phone.position.set(-0.3, 0.76, -0.95); S.phone.rotation.y = 0.3; g.add(S.phone);
  S.nameplate = makeNameplate('THE PRESIDENT'); S.nameplate.position.set(0.3, 0.76, -0.6); g.add(S.nameplate);
  S.flagL = makeFlagStand('mol', 2.0); S.flagL.position.set(-2.0, 0, -2.1); g.add(S.flagL);
  S.flagR = makeFlagStand('mol', 2.0); S.flagR.position.set(1.9, 0, -2.1); S.flagR.rotation.y = Math.PI; g.add(S.flagR);
  const lampM = new THREE.MeshStandardMaterial({ color: '#fff6e0', emissive: '#fff0d0', emissiveIntensity: 1.6 }); at(mesh(cyl(0.3, 0.3, 0.06, 16), lampM, { cast: false }), 0, H - 0.03, -0.6, g);
}

// a Berlin street on the night of 2-3 October 1990: two prefab panel blocks, a wide cobbled street, street lamps, two
// flagpoles (the flag of the GDR coming down, the black-red-gold flag of Germany going up), a crowd in the distance
function buildBerlin(scene) {
  const g = at(new THREE.Group(), BERLIN.x, 0, BERLIN.z, scene); S.berlin = g;
  at(mesh(new THREE.PlaneGeometry(800, 800, 32, 32).rotateX(-Math.PI / 2), sm('#3a3a3c', 0.9), { cast: false }), 0, 0, 0, g);
  for (let x = -150; x < 150; x += 30) { at(mesh(box(30, 0.04, 22), texMat(rep(TEX.cobble, 6, 6), 0.8), { cast: false }), x + 15, 0.02, 0, g); for (const s of [-1, 1]) at(mesh(box(30, 0.16, 5), sm('#7a7874', 0.85), { cast: false }), x + 15, 0.08, s * 13.5, g); }   // pavements beside the street (top 16 cm)
  const pm = texMat(rep(TEX.panel, 8, 2), 0.85);
  for (const [x, z, w] of [[-30, -32, 70], [55, -32, 60], [-40, 34, 60], [40, 34, 70]]) at(mesh(box(w, 16, 14), pm), x, 8, z, g);
  for (const [x, z] of [[-140, -60], [140, -70], [-120, 80], [150, 90], [0, -110], [0, 120]]) at(mesh(box(60, 30, 14), pm), x, 15, z, g);
  // the TV tower on the skyline (simplified): a tall shaft with a sphere
  at(mesh(cyl(2.5, 5, 200, 10), sm('#b8b8bc', 0.6)), -60, 100, -380, g); at(mesh(new THREE.SphereGeometry(16, 16, 12), sm('#9aa0a8', 0.4, { metal: 0.5 })), -60, 210, -380, g); at(mesh(cyl(0.8, 1.6, 60, 6), sm('#d8d0c8', 0.6)), -60, 255, -380, g);
  // street lamps
  S.berlinLamps = [];
  const lampM = new THREE.MeshStandardMaterial({ color: '#ffe0a0', emissive: '#ffc860', emissiveIntensity: 2.5 });
  for (let x = -80; x <= 80; x += 20) for (const s of [-1, 1]) { const l = at(new THREE.Group(), x + (s > 0 ? 10 : 0), 0.16, s * 12.2, g); at(mesh(cyl(0.08, 0.1, 6, 8), sm('#3a3c40', 0.5)), 0, 3, 0, l); at(mesh(box(0.3, 0.16, 0.7), sm('#2a2a2c', 0.5)), 0, 6.0, -s * 0.3, l); at(mesh(box(0.24, 0.02, 0.5), lampM, { cast: false }), 0, 5.91, -s * 0.3, l); S.berlinLamps.push(l); }
  // two flagpoles in front of the block (the poles' flags are animated by the scene)
  S.gdrPole = makeFlagpole('gdr', 9, 2.4, 1.45); S.gdrPole.position.set(-4, 0.16, -14); g.add(S.gdrPole);
  S.dePole = makeFlagpole('de', 9, 2.4, 1.45); S.dePole.position.set(4, 0.16, -14); g.add(S.dePole);
  // the crowd further down the street: simple standing figures, instanced
  const cr = rng(1990), crowd = [], heads = [];
  for (let i = 0; i < 260; i++) { const x = 18 + cr() * 70, z = (cr() - 0.5) * 20; if (Math.abs(z) > 10.5 || crowd.some(M => Math.hypot(M.elements[12] - x, M.elements[14] - z) < 0.62)) continue; const s = 0.92 + cr() * 0.16; crowd.push(TRS(x, 0.04, z, cr() * 6.28, s)); heads.push(TRS(x, 0.04 + 1.5 * s, z, 0, s)); }
  const bodyGeo = new THREE.BoxGeometry(0.5, 1.45, 0.3); bodyGeo.translate(0, 0.725, 0); const headGeo = new THREE.BoxGeometry(0.3, 0.3, 0.28); headGeo.translate(0, 0.17, 0);
  const cm = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.9 }); const cb = instanced(bodyGeo, cm, crowd); const tint = new THREE.Color();
  crowd.forEach((_, i) => { tint.set(['#3a3e4a', '#5a4a3a', '#2a2a2e', '#6a5a5a', '#4a5a6a', '#7a6a4a'][i % 6]); cb.setColorAt(i, tint); }); cb.instanceColor.needsUpdate = true;
  g.add(cb, instanced(headGeo, sm('#e8c0a0', 0.8), heads));
}

// a forest in West Germany at night (1983): spruce and pine, a muddy track, a canvas tent, crates
function buildForest(scene) {
  const g = at(new THREE.Group(), FOREST.x, 0, FOREST.z, scene); S.forest = g;
  at(mesh(new THREE.PlaneGeometry(600, 600, 30, 30).rotateX(-Math.PI / 2), texMat(TEX.forest, 0.95), { cast: false }), 0, 0, 0, g);
  at(mesh(new THREE.PlaneGeometry(4, 200, 1, 20).rotateX(-Math.PI / 2), sm('#4a3e30', 0.95), { cast: false }), 0, 0.012, 0, g);   // the track (1.2 cm above the forest floor)
  const tg = (() => { const geos = []; const trunk = new THREE.CylinderGeometry(0.12, 0.2, 3, 6); trunk.translate(0, 1.5, 0); geos.push(trunk);
    for (let k = 0; k < 4; k++) { const c = new THREE.ConeGeometry(1.9 - k * 0.38, 2.6, 7); c.translate(0, 2.6 + k * 1.6, 0); geos.push(c); }
    const cols = []; const merged = []; geos.forEach((gg, i) => { const ng = gg.toNonIndexed(); const col = new THREE.Color(i === 0 ? '#4a3a2a' : '#1e3420'); for (let v = 0; v < ng.attributes.position.count; v++) cols.push(col.r, col.g, col.b); merged.push(ng); });
    const m = new THREE.BufferGeometry(); const pos = []; merged.forEach(ng => pos.push(...ng.attributes.position.array)); m.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); m.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3)); m.computeVertexNormals(); return m; })();
  const r = rng(1983), trees = []; for (let i = 0; i < 4000 && trees.length < 1400; i++) { const x = (r() - 0.5) * 300, z = (r() - 0.5) * 300; if (Math.abs(x) < 4.5 || Math.hypot(x - 8, z + 2) < 7) continue; trees.push(TRS(x, 0, z, r() * 6.28, 0.9 + r() * 0.6)); }
  g.add(instanced(tg, new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.9, vertexColors: true, flatShading: true }), trees));
  // a canvas tent (a ridge tent) and crates
  const tent = at(new THREE.Group(), 8, 0, -2, g); tent.rotation.y = 0.3; S.tent = tent;
  const tri = new THREE.Shape([new THREE.Vector2(-1.6, 0), new THREE.Vector2(1.6, 0), new THREE.Vector2(0, 2.0)]); const tgeo = new THREE.ExtrudeGeometry(tri, { depth: 4, bevelEnabled: false }); tgeo.translate(0, 0, -2);
  at(mesh(tgeo, sm('#4a5236', 0.95)), 0, 0, 0, tent);
  for (const [x, z, ry] of [[4.8, 1.6, 0.2], [5.4, 2.5, -0.3]]) { const c = at(mesh(box(0.9, 0.5, 0.5), sm('#4a5236', 0.8)), x, 0.25, z, g); c.rotation.y = ry; }
  at(mesh(box(0.5, 0.36, 0.3), sm('#3a4030', 0.7)), 5.4, 0.68, 2.5, g);   // a field radio standing on the crate
}

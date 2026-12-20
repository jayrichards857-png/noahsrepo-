// Sets for "The Great Maple Syrup Heist": a rented warehouse in Saint-Louis-de-Blandford, Quebec (flat farmland and
// forest south-east of Trois-Rivières), where the producers' federation kept part of its strategic reserve of maple syrup
// in white steel drums stacked on pallets. Also: the access road and highway, the thieves' remote sugar shack in the
// woods, and a sugar bush with sap buckets.
//   The warehouse is centred on the origin, 62 x 38 m, its dock doors facing +z towards the highway (z = 75).
//   Rule against flicker: no two surfaces share a plane while facing the same way. Floors, roads, markings and
//   decals sit at least 5 mm (most 2 cm or more) apart; touching parts meet face to face from opposite sides.
import { THREE, mat, mesh, box, cyl, at, rng, V } from './engine.js';
import { drumGeo, palletGeo, DR, PAL_H, TIER, makeDrum, DRUM_WHITE, spruceGeo, mapleGeo, crownGeo, makeSapBucket, sm } from './props.js';

export const S = {}, TEX = {};
export const WH = { x0: -31, x1: 31, z0: -19, z1: 19, H: 9, RIDGE: 10.6 };
export const DOORS = [-16, 0, 16];                    // dock door centres (x) on the front wall; 4.4 m wide, 4.6 m tall
export const BLOCKS = [-15.95, -10.25, -4.55, 1.15, 6.85];   // z centres of the double rows of pallets (aisles between)
export const PX = (() => { const a = []; for (let i = -23; i <= 23; i++) if (Math.abs(i) >= 2) a.push(i * 1.25); return a; })();
export const NT = 5;                                   // tiers per stack
export const ROAD_Z = 75, GROUND_Y = -0.1;
export const SHACK = V(-420, 0, -260), GROVE = V(-150, 0, -120);
// hero slots (built as separate pallets and drums, left out of the instanced crowd): [block, row (-1 back / +1 front), x, tier]
export const SLOTS = { ret: [4, 1, 7.5, 4], climb: [3, 1, -10, 4], climb2: [3, 1, -11.25, 4], climb3: [3, 1, -8.75, 4], open: [4, 1, 3.75, 0] };

function canvasTex(w, h, draw, rep = [1, 1]) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
const rep = (t, x, y) => { const c = t.clone(); c.repeat.set(x, y); c.needsUpdate = true; return c; };
const texMat = (t, rough = 0.9, extra = {}) => new THREE.MeshStandardMaterial({ map: t, roughness: rough, ...extra });
const speck = (g, w, h, n, cols, r, smin = 1, smax = 3) => { for (let i = 0; i < n; i++) { g.fillStyle = cols[Math.floor(r() * cols.length)]; const s = smin + r() * (smax - smin); g.fillRect(r() * w, r() * h, s, s); } };

function makeTextures() {
  const r = rng(2012);
  TEX.snow = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#eef2f6'; g.fillRect(0, 0, w, h); speck(g, w, h, 2600, ['rgba(170,186,204,0.16)', 'rgba(255,255,255,0.5)', 'rgba(140,150,170,0.08)'], r, 1, 5); }, [400, 400]);
  TEX.concrete = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#9a9a96'; g.fillRect(0, 0, w, h); speck(g, w, h, 3000, ['rgba(60,60,58,0.12)', 'rgba(200,200,196,0.12)'], r, 1, 3); g.fillStyle = 'rgba(40,40,40,0.35)'; g.fillRect(0, 0, w, 2); g.fillRect(0, 0, 2, h); }, [10, 6]);
  TEX.asphalt = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#3c3e40'; g.fillRect(0, 0, w, h); speck(g, w, h, 4000, ['rgba(20,20,22,0.35)', 'rgba(120,120,124,0.2)', 'rgba(230,234,240,0.1)'], r, 1, 3); }, [40, 4]);
  // corrugated cladding: vertical ribs, beige
  TEX.clad = canvasTex(128, 128, (g, w, h) => { for (let x = 0; x < w; x++) { const v = 0.5 + 0.5 * Math.cos(x / w * Math.PI * 2 * 8); g.fillStyle = `rgb(${196 + v * 26},${188 + v * 24},${168 + v * 22})`; g.fillRect(x, 0, 1, h); } speck(g, w, h, 160, ['rgba(120,100,70,0.08)'], r, 1, 3); }, [40, 1]);
  TEX.liner = canvasTex(128, 128, (g, w, h) => { for (let x = 0; x < w; x++) { const v = 0.5 + 0.5 * Math.cos(x / w * Math.PI * 2 * 4); g.fillStyle = `rgb(${210 + v * 20},${212 + v * 20},${210 + v * 20})`; g.fillRect(x, 0, 1, h); } }, [30, 1]);
  TEX.door = canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#c8cccc'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 32) { g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(0, y, w, 2); g.fillStyle = 'rgba(255,255,255,0.3)'; g.fillRect(0, y + 2, w, 2); } }, [1, 1]);
  TEX.planks = canvasTex(256, 256, (g, w, h) => { for (let x = 0; x < w; x += 32) { const v = r(); g.fillStyle = `rgb(${110 + v * 30},${84 + v * 22},${60 + v * 14})`; g.fillRect(x, 0, 31, h); g.fillStyle = 'rgba(20,14,8,0.55)'; g.fillRect(x + 31, 0, 1, h); } speck(g, w, h, 500, ['rgba(40,26,14,0.25)'], r, 1, 3); }, [2, 1]);
  TEX.tin = canvasTex(64, 64, (g, w, h) => { for (let x = 0; x < w; x++) { const v = 0.5 + 0.5 * Math.cos(x / w * Math.PI * 8); g.fillStyle = `rgb(${110 + v * 30},${112 + v * 30},${116 + v * 30})`; g.fillRect(x, 0, 1, h); } speck(g, w, h, 80, ['rgba(120,70,40,0.25)'], r, 1, 4); }, [6, 1]);
  TEX.field = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#e6ebf0'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 8) { g.fillStyle = 'rgba(120,110,96,0.16)'; g.fillRect(0, y, w, 2); } speck(g, w, h, 900, ['rgba(110,100,86,0.15)'], r, 1, 2); }, [20, 20]);
}

const instanced = (geo, material, mats, { cast = true, receive = true } = {}) => { const m = new THREE.InstancedMesh(geo, material, mats.length); mats.forEach((M, i) => m.setMatrixAt(i, M)); m.castShadow = cast; m.receiveShadow = receive; m.instanceMatrix.needsUpdate = true; m.computeBoundingSphere(); return m; };
const TRS = (x, y, z, ry = 0, s = 1) => new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, ry, 0)), V(s, s, s));

export function slotPos([b, row, x, tier]) { return V(x, tier * TIER, BLOCKS[b] + row * 0.625); }
export const DRUM_OFF = [[-0.305, -0.305], [0.305, -0.305], [-0.305, 0.305], [0.305, 0.305]];

export function buildSets(scene) {
  makeTextures();
  const root = new THREE.Group(); scene.add(root); S.root = root;
  // ---------------- ground ----------------
  const snowM = texMat(TEX.snow, 0.95); S.snowM = snowM;
  const ground = at(mesh(new THREE.PlaneGeometry(5000, 5000).rotateX(-Math.PI / 2), snowM, { cast: false }), 0, GROUND_Y, 0, root); S.ground = ground;
  // ploughed field patches with stubble rows (2 cm above the snow plane)
  const fieldM = texMat(TEX.field, 0.95); S.fieldM = fieldM;
  for (const [x, z, w, d] of [[260, -60, 300, 220], [-120, 260, 360, 200], [420, 320, 260, 240], [-460, 140, 280, 260], [180, -420, 380, 220], [-260, -560, 300, 200]]) at(mesh(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2), fieldM, { cast: false }), x, GROUND_Y + 0.02, z, root);
  // ---------------- warehouse ----------------
  const wh = new THREE.Group(); root.add(wh); S.wh = wh;
  const cladM = texMat(TEX.clad, 0.6, { metalness: 0.2 }), linerM = texMat(TEX.liner, 0.7), floorM = texMat(TEX.concrete, 0.8), roofM = sm('#f0f3f6', 0.7), roofIn = sm('#b8bcc0', 0.6, { metal: 0.3 });
  S.roofM = roofM;
  const { x0, x1, z0, z1, H, RIDGE } = WH;
  at(mesh(box(x1 - x0 + 8, 0.4, z1 - z0 + 0.4), floorM, { cast: false }), 0, -0.2, 0, wh);   // slab, top at y = 0
  const apronM = texMat(rep(TEX.asphalt, 12, 4), 0.85);
  at(mesh(box(90, 0.4, 26), apronM, { cast: false }), 0, -0.2, z1 + 0.2 + 13, wh);          // the yard in front (top y = 0, beside the slab)
  // walls: [outer, inner] faces; boxes are 0.2 thick
  const wallMat = inner => { const a = [cladM, cladM, cladM, cladM, cladM, cladM]; return a.map((m, i) => (i === inner ? linerM : m)); };
  const W = (w, h, d, x, y, z, inner) => { const m = new THREE.Mesh(box(w, h, d), wallMat(inner)); m.castShadow = m.receiveShadow = true; return at(m, x, y, z, wh); };
  W(0.2, H, z1 - z0, x0 - 0.1, H / 2, 0, 0); W(0.2, H, z1 - z0, x1 + 0.1, H / 2, 0, 1);   // ends (inner faces: +x for the west wall, -x for the east)
  W(x1 - x0 + 0.4, H, 0.2, 0, H / 2, z0 - 0.1, 4);                                          // back wall
  // front wall with three door openings (4.4 x 4.6)
  let xs = x0 - 0.2; for (const dx of [...DOORS, x1 + 2.4]) { const a = dx - 2.2; if (a > xs) W(a - xs, H, 0.2, (a + xs) / 2, H / 2, z1 + 0.1, 5); xs = dx + 2.2; }
  for (const dx of DOORS) W(4.4, H - 4.6, 0.2, dx, 4.6 + (H - 4.6) / 2, z1 + 0.1, 5);
  // gables (triangles at the ends), built from a thin extruded triangle
  const tri = new THREE.Shape([new THREE.Vector2(z0 - 0.2, 0), new THREE.Vector2(z1 + 0.2, 0), new THREE.Vector2(0, RIDGE - H)]);
  for (const s of [-1, 1]) { const gg = new THREE.ExtrudeGeometry(tri, { depth: 0.2, bevelEnabled: false }); gg.rotateY(Math.PI / 2); const m = at(mesh(gg, cladM), (s < 0 ? x0 - 0.2 : x1), H, 0, wh); m.scale.x = 1; }
  // roof: two sloping slabs with an overhang; white with snow on top, grey steel underneath; they do not cast shadows so the
  // interior can be lit from above
  const slope = Math.atan2(RIDGE - H, z1); const rl = Math.hypot(RIDGE - H, z1) + 0.8;
  for (const s of [-1, 1]) { const m = new THREE.Mesh(box(x1 - x0 + 1.4 + (s > 0 ? 0.02 : 0), 0.18, rl), [roofIn, roofIn, roofM, roofIn, roofIn, roofIn]); m.castShadow = false; m.receiveShadow = true;
    m.position.set(0, (H + RIDGE) / 2 + 0.08, s * rl / 2 * Math.cos(slope) - s * 0.35); m.rotation.x = s * slope; wh.add(m); S['roof' + s] = m; }
  // interior: wall columns, roof rafters (I-section), purlins, high-bay lamps
  const steel = sm('#5a6470', 0.5, { metal: 0.5 });
  for (let x = -30; x <= 30; x += 6) { for (const s of [-1, 1]) at(mesh(box(0.3, H, 0.3), steel), x, H / 2, s * (z1 - 0.3), wh);
    for (const s of [-1, 1]) { const raf = at(mesh(box(0.22, 0.6, Math.hypot(RIDGE - H, z1) - 0.1), steel), x, (H + RIDGE) / 2 - 0.45, s * z1 / 2, wh); raf.rotation.x = s * slope; raf.castShadow = false; } }
  for (let k = 1; k < 6; k++) for (const s of [-1, 1]) { const z = s * k * z1 / 6, y = RIDGE - (RIDGE - H) * k / 6 - 0.86; at(mesh(box(x1 - x0 - 0.4, 0.14, 0.1), steel, { cast: false }), 0, y, z, wh); }
  S.lamps = [];
  const lampHouse = sm('#3a4048', 0.5, { metal: 0.6 }).clone(); lampHouse.side = THREE.DoubleSide; const lampM = new THREE.MeshStandardMaterial({ color: '#ffffff', emissive: '#f4f8ff', emissiveIntensity: 2.2 }); S.lampM = lampM;
  for (const z of [-13.1, -7.4, -1.7, 4.0, 12.5]) for (let x = -24; x <= 24; x += 8) { const g = at(new THREE.Group(), x, 8.0, z, wh);
    at(mesh(new THREE.CylinderGeometry(0.1, 0.42, 0.45, 12, 1, true), lampHouse, { cast: false }), 0, 0.225, 0, g);
    at(mesh(new THREE.CircleGeometry(0.4, 12).rotateX(Math.PI / 2), lampM, { cast: false }), 0, 0.02, 0, g);
    at(mesh(cyl(0.012, 0.012, 1.0, 4), lampHouse, { cast: false }), 0, 0.95, 0, g); S.lamps.push(g); }
  // floor markings: yellow aisle lines, 8 mm above the floor
  const yel = sm('#d8b020', 0.6);
  for (const zc of BLOCKS) for (const s of [-1, 1]) at(mesh(box(58.5, 0.008, 0.1), yel, { cast: false }), 0, 0.004 + 0.004, zc + s * 1.45, wh);
  // dock doors: sectional doors that roll up (S.doors[i].userData.set(k))
  const doorM = texMat(TEX.door, 0.5, { metalness: 0.3 }); S.doors = DOORS.map(dx => { const d = at(mesh(box(4.3, 4.6, 0.06), doorM), dx, 2.3, z1 + 0.27, wh); d.userData.set = k => { d.scale.y = 1 - 0.92 * k; d.position.y = 4.6 - 2.3 * d.scale.y; }; return d; });
  for (const dx of DOORS) { for (const s of [-1, 1]) at(mesh(box(0.14, 4.7, 0.14), sm('#c8a020', 0.5)), dx + s * 2.3, 2.35, z1 + 0.28, wh); }   // yellow bollards / jambs
  // wall-pack lights over the doors (orange sodium)
  S.packM = new THREE.MeshStandardMaterial({ color: '#ffd8a0', emissive: '#ffb050', emissiveIntensity: 0 });
  for (const dx of [...DOORS, -26, 26]) { const g = at(new THREE.Group(), dx, 5.6, z1 + 0.35, wh); at(mesh(box(0.5, 0.32, 0.3), sm('#2a2a2c', 0.5)), 0, 0, 0, g); at(mesh(box(0.42, 0.02, 0.22), S.packM, { cast: false }), 0, -0.17, 0.0, g); }
  // snow heaped along the walls and the yard (plough banks), and on the ground around the building
  const snowHeap = sm('#f2f5f8', 0.95);
  const heap = (x, z, sx, sy, sz) => { const m = at(mesh(new THREE.SphereGeometry(1, 10, 6), snowHeap), x, GROUND_Y, z, root); m.scale.set(sx, sy, sz); return m; };
  S.heaps = [];
  for (let x = -40; x <= 40; x += 4.5) { if (Math.abs(x - 20) < 7) continue; S.heaps.push(heap(x + Math.sin(x) * 0.8, z1 + 26.6 + Math.cos(x) * 0.5, 3.2, 1.1 + 0.3 * Math.sin(x * 1.7), 1.8)); }
  for (let z = -20; z <= 44; z += 4.5) for (const s of [-1, 1]) S.heaps.push(heap(s * (45.4 + Math.sin(z) * 0.5), z, 1.8, 1.0 + 0.3 * Math.cos(z), 3.0));
  for (let x = -30; x <= 30; x += 5) S.heaps.push(heap(x, z0 - 1.4, 2.8, 0.9, 1.3));
  // ---------------- the barrel crowd ----------------
  const skip = new Set(Object.values(SLOTS).map(s => s.join(',')));
  const palM = [], drM = [], drumInfo = [];
  BLOCKS.forEach((zc, b) => { for (const row of [-1, 1]) for (const x of PX) for (let t = 0; t < NT; t++) { if (skip.has([b, row, x, t].join(','))) continue; const y = t * TIER, z = zc + row * 0.625;
    palM.push(TRS(x, y, z)); DRUM_OFF.forEach(([dx, dz], k) => { drM.push(TRS(x + dx, y + PAL_H, z + dz, (x * 3.1 + k) % 6.28)); drumInfo.push({ x: x + dx, y: y + PAL_H, z: z + dz, b, row, t }); }); } });
  const drumMat = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.5, metalness: 0.2, vertexColors: true });
  const drums = instanced(drumGeo(12), drumMat, drM); S.drums = drums; S.drumInfo = drumInfo; S.drumMats = drM;
  const tint = new THREE.Color(); const rr = rng(7); drM.forEach((_, i) => { const v = 0.9 + 0.1 * rr(); tint.setRGB(v * 0.98, v * 0.97, v * 0.94); drums.setColorAt(i, tint); }); drums.instanceColor.needsUpdate = true;
  drums.userData.clipInst = { kind: 'drum', r: DR.hoop, h: DR.h };
  const pallets = instanced(palletGeo(), new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.9, vertexColors: true }), palM); S.pallets = pallets;
  pallets.userData.clipInst = { kind: 'box', sx: 1.2, sy: PAL_H, sz: 1.2 };
  wh.add(drums, pallets);
  // hero slots: a pallet and four drums each
  S.slots = {}; const palGeo = palletGeo(), palMat = pallets.material;
  for (const [k, s] of Object.entries(SLOTS)) { const g = new THREE.Group(); g.position.copy(slotPos(s)); const p = mesh(palGeo, palMat); g.add(p); const ds = DRUM_OFF.map(([dx, dz]) => { const d = makeDrum(); d.position.set(dx, PAL_H, dz); g.add(d); return d; }); g.userData = { pal: p, drums: ds, home: g.position.clone() }; wh.add(g); S.slots[k] = g; }
  // ---------------- forests, hedgerows, farms ----------------
  const r = rng(46);
  const clear = (x, z) => (Math.abs(x) < 70 && z > -60 && z < 62) || Math.abs(z - ROAD_Z) < 16 || (Math.abs(x - 20) < 12 && z > 40 && z < 80) ||
    [[260, -60, 300, 220], [-120, 260, 360, 200], [420, 320, 260, 240], [-460, 140, 280, 260], [180, -420, 380, 220], [-260, -560, 300, 200]].some(([fx, fz, w, d]) => Math.abs(x - fx) < w / 2 + 4 && Math.abs(z - fz) < d / 2 + 4) ||
    Math.hypot(x - SHACK.x, z - SHACK.z) < 14 || Math.hypot(x - GROVE.x, z - GROVE.z) < 75;
  const spr = [], map = [], near = [];
  for (let i = 0; i < 26000 && spr.length + map.length < 9000; i++) { const x = (r() - 0.5) * 2400, z = (r() - 0.5) * 2400; if (clear(x, z)) continue;
    const dense = 0.5 + 0.5 * Math.sin(x * 0.006 + 1.3) * Math.cos(z * 0.005 - 0.4); if (r() > 0.25 + dense * 0.75) continue;
    const s = 0.8 + r() * 0.7; if (r() < 0.62) spr.push(TRS(x, GROUND_Y, z, r() * 6.28, s * 1.3)); else map.push(TRS(x, GROUND_Y, z, r() * 6.28, s * 1.15)); }
  // a ring of sugar maples close around the warehouse lot (they leaf out in the time-lapse)
  for (let i = 0; i < 70; i++) { const a = r() * Math.PI * 2, d = 78 + r() * 40, x = Math.sin(a) * d, z = Math.cos(a) * d * 0.8 - 6; if (Math.abs(z - ROAD_Z) < 16 || (Math.abs(x - 20) < 12 && z > 40)) continue; near.push(TRS(x, GROUND_Y, z, r() * 6.28, 1.0 + r() * 0.35)); }
  // the sugar bush (the grove)
  const grove = []; for (let i = 0; i < 400 && grove.length < 60; i++) { const a = r() * 6.28, d = 4.5 + r() * 66; const x = GROVE.x + Math.sin(a) * d, z = GROVE.z + Math.cos(a) * d; if (grove.some(([gx, gz]) => Math.hypot(gx - x, gz - z) < 3.6)) continue; grove.push([x, z, r() * 6.28, 1.0 + r() * 0.3]); }
  S.grove = grove;
  // trees around the shack
  for (let i = 0; i < 160; i++) { const a = r() * 6.28, d = 16 + r() * 70; spr.push(TRS(SHACK.x + Math.sin(a) * d, GROUND_Y, SHACK.z + Math.cos(a) * d, r() * 6.28, 1.1 + r() * 0.6)); }
  const sprM = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.9, vertexColors: true, flatShading: true });
  const mapM = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.9, vertexColors: true, flatShading: true });
  S.spruce = instanced(spruceGeo(), sprM, spr); root.add(S.spruce);
  S.maples = instanced(mapleGeo(3), mapM, map); root.add(S.maples);
  const nearAll = [...near, ...grove.map(([x, z, ry, s]) => TRS(x, GROUND_Y, z, ry, s))];
  S.nearMaples = instanced(mapleGeo(5), mapM, nearAll); root.add(S.nearMaples); S.nearMats = nearAll;
  S.crowns = instanced(crownGeo(), new THREE.MeshStandardMaterial({ color: '#5e8a3a', roughness: 0.9, vertexColors: true, flatShading: true }), nearAll); S.crowns.visible = false; root.add(S.crowns);
  S.groveTrees = grove;
  // sap buckets on the grove maples (one or two per trunk, at 1.1 m, facing outward)
  S.buckets = [];
  grove.forEach(([x, z, ry, s], i) => { for (let k = 0; k < (i % 3 ? 1 : 2); k++) { const a = ry + k * 2.4, b = makeSapBucket(); b.position.set(x + Math.sin(a) * 0.26 * s, GROUND_Y + 1.25, z + Math.cos(a) * 0.26 * s); b.rotation.y = a; root.add(b); S.buckets.push(b); } });
  // farms in the distance: house, red barn, silo
  const farm = (x, z, ry) => { const g = at(new THREE.Group(), x, GROUND_Y, z, root); g.rotation.y = ry;
    at(mesh(box(9, 6, 7), sm('#e8e2d4', 0.8)), 0, 3, 0, g); const hr = at(mesh(new THREE.CylinderGeometry(0.01, 5.4, 3, 4, 1).rotateY(Math.PI / 4), sm('#3a3a40', 0.6)), 0, 7.5, 0, g); hr.scale.set(1.3, 1, 1.0);
    at(mesh(box(16, 8, 11), sm('#8a2a22', 0.8)), 22, 4, -6, g); const br = at(mesh(new THREE.CylinderGeometry(0.01, 9.4, 4.5, 4, 1).rotateY(Math.PI / 4), sm('#dfe4ea', 0.8)), 22, 10.25, -6, g); br.scale.set(1.2, 1, 0.85);
    at(mesh(new THREE.CylinderGeometry(3, 3, 16, 14), sm('#c8ccd0', 0.5, { metal: 0.4 })), 36, 8, -2, g); at(mesh(new THREE.SphereGeometry(3.02, 14, 6, 0, 6.29, 0, Math.PI / 2), sm('#a8acb0', 0.5, { metal: 0.4 })), 36, 16, -2, g); };
  [[300, 40, 0.3], [-260, 150, -0.6], [480, -220, 1.2], [-520, -80, 0.1], [120, 380, -1.0], [-80, -420, 0.7], [620, 160, 0.2], [-340, 420, 2.0]].forEach(f => farm(...f));
  // ---------------- roads ----------------
  const roadM = texMat(rep(TEX.asphalt, 160, 1), 0.85);
  at(mesh(box(4000, 0.06, 11), roadM, { cast: false }), 0, GROUND_Y + 0.03, ROAD_Z, root);          // the highway (top 6 cm above the snow plane)
  at(mesh(box(8, 0.06, 25.5), roadM, { cast: false }), 20, GROUND_Y + 0.03, 56.75, root);   // the access road (top at the same height but beside it, not over it)
  const lineW = sm('#e8e8e0', 0.6), lineY = sm('#d8b020', 0.6);
  for (let x = -2000; x < 2000; x += 12) at(mesh(box(5, 0.012, 0.14), lineW, { cast: false }), x, GROUND_Y + 0.066, ROAD_Z, root);
  for (const s of [-1, 1]) at(mesh(box(4000, 0.012, 0.14), lineY, { cast: false }), 0, GROUND_Y + 0.066, ROAD_Z + s * 5.1, root);
  // plough banks along the highway, and power poles
  const bank = sm('#e8eef2', 0.95); for (const s of [-1, 1]) for (let x = -1400; x < 1400; x += 14) { if (s < 0 && Math.abs(x - 20) < 10) continue; const m = at(mesh(new THREE.SphereGeometry(1, 8, 5), bank, { cast: false }), x + Math.sin(x) * 2, GROUND_Y, ROAD_Z + s * (7.2 + Math.cos(x * 0.7) * 0.4), root); m.scale.set(8, 0.9 + 0.3 * Math.sin(x * 0.3), 1.4); }
  const poleM = sm('#4a3a2c', 0.9); for (let x = -1400; x < 1400; x += 45) { at(mesh(cyl(0.14, 0.18, 11, 6), poleM), x, GROUND_Y + 5.5, ROAD_Z + 10, root); at(mesh(box(2.4, 0.14, 0.14), poleM), x, GROUND_Y + 10.2, ROAD_Z + 10, root); }
  // ---------------- the sugar shack ----------------
  buildShack(root);
}

// the thieves' shack in the woods: 7 x 5 m board walls on a plank floor (top 0.3 m), a tin gable roof with a steam vent;
// inside: a horizontal stainless tank on stands, drums, a pump, a bench, bare bulbs. Local x along the long side.
function buildShack(root) {
  const g = new THREE.Group(); g.position.copy(SHACK); root.add(g); S.shack = g;
  const plank = texMat(rep(TEX.planks, 3, 1), 0.85), plankIn = texMat(rep(TEX.planks, 3, 1), 0.9, { color: '#d8c8b0' }), tin = texMat(rep(TEX.tin, 8, 1), 0.5, { metalness: 0.5 }), floorM = texMat(rep(TEX.planks, 4, 3), 0.85, { color: '#c8b8a0' });
  at(mesh(box(7.4, 0.4, 5.4), floorM, { cast: false }), 0, 0.0, 0, g);           // floor: top at y 0.2 (FY), 0.3 m above the snow
  const FY = 0.3 + GROUND_Y; S.shackFloor = FY;                                                    // floor top in world y relative to the shack origin
  const wall = (w, h, d, x, y, z, inner) => { const m = new THREE.Mesh(box(w, h, d), [0, 1, 2, 3, 4, 5].map(i => (i === inner ? plankIn : plank))); m.castShadow = m.receiveShadow = true; return at(m, x, y, z, g); };
  const WH2 = 2.6;
  wall(0.12, WH2, 5.0, -3.56, FY + WH2 / 2, 0, 0); wall(0.12, WH2, 5.0, 3.56, FY + WH2 / 2, 0, 1);
  wall(7.24, WH2, 0.12, 0, FY + WH2 / 2, -2.56, 4);
  // front wall with a door (1.0 x 2.0) and a window (0.9 x 0.7)
  wall(2.2, WH2, 0.12, -2.52, FY + WH2 / 2, 2.56, 5); wall(3.84, WH2, 0.12, 1.70, FY + WH2 / 2, 2.56, 5); wall(1.2, WH2 - 2.0, 0.12, -0.82, FY + 2.0 + (WH2 - 2.0) / 2, 2.56, 5);
  // window in the back wall: a dark night pane set 3 cm inside the wall face
  S.paneM = new THREE.MeshStandardMaterial({ color: '#0c1420', emissive: '#1a2a44', emissiveIntensity: 0.6, roughness: 0.2 });
  at(mesh(box(0.9, 0.7, 0.01), S.paneM, { cast: false }), 1.2, FY + 1.5, -2.475, g);
  for (const [w, h, x, y, d] of [[1.0, 0.06, 1.2, 1.88, 0.05], [1.0, 0.06, 1.2, 1.12, 0.05], [0.06, 0.78, 0.68, 1.5, 0.04], [0.06, 0.78, 1.72, 1.5, 0.04], [0.04, 0.68, 1.2, 1.5, 0.03]]) at(mesh(box(w, h, d), sm('#e8e0d0', 0.7)), x, FY + y, -2.475, g);
  // gable roof along x, with a steam vent (cupola) on the ridge
  const pitch = 0.62, rl = 2.9 / Math.cos(pitch) + 0.2;
  for (const s of [-1, 1]) { const m = at(mesh(box(s > 0 ? 7.92 : 7.9, 0.06, rl), tin), 0, FY + WH2 + Math.tan(pitch) * 2.7 / 2 + 0.05, s * 1.35, g); m.rotation.x = s * pitch; m.castShadow = false; }
  const gab = new THREE.Shape([new THREE.Vector2(-2.62, 0), new THREE.Vector2(2.62, 0), new THREE.Vector2(0, Math.tan(pitch) * 2.62)]);
  for (const s of [-1, 1]) { const gg = new THREE.ExtrudeGeometry(gab, { depth: 0.12, bevelEnabled: false }); gg.rotateY(Math.PI / 2); at(mesh(gg, plank), s < 0 ? -3.62 : 3.5, FY + WH2, 0, g); }
  const cup = at(new THREE.Group(), 0, FY + WH2 + Math.tan(pitch) * 2.62 + 0.05, 0, g); at(mesh(box(1.4, 0.7, 0.9), plank), 0, 0.3, 0, cup); for (const s of [-1, 1]) { const m = at(mesh(box(s > 0 ? 1.72 : 1.7, 0.05, 0.75), tin), 0, 0.78, s * 0.3, cup); m.rotation.x = s * 0.5; }
  // inside: a horizontal stainless tank on two stands along the back wall
  const ss = sm('#c8ccd0', 0.22, { metal: 0.85 });
  const tank = at(new THREE.Group(), -0.6, FY, -1.55, g); S.shackTank = tank;
  at(mesh(new THREE.CylinderGeometry(0.62, 0.62, 2.6, 20).rotateZ(Math.PI / 2), ss), 0, 1.05, 0, tank);
  for (const x of [-0.9, 0.9]) { at(mesh(box(0.12, 0.45, 1.0), sm('#4a4a4c', 0.5, { metal: 0.5 })), x, 0.225, 0, tank); }
  at(mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.16, 12), ss), 0.4, 1.73, 0, tank);   // fill port on top
  at(mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.3, 8).rotateZ(Math.PI / 2), ss), 1.45, 0.6, 0, tank);   // outlet valve
  // a small transfer pump on the floor, a bench, a coil of hose, bare bulbs on wires
  const pump = at(new THREE.Group(), 1.15, FY, -0.5, g); S.pump = pump; at(mesh(box(0.5, 0.3, 0.32), sm('#2a4a8a', 0.5)), 0, 0.15, 0, pump); at(mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.36, 12).rotateZ(Math.PI / 2), sm('#3a3a3c', 0.5, { metal: 0.5 })), 0, 0.2, 0.0, pump);
  const bench = at(new THREE.Group(), 2.6, FY, -1.9, g); at(mesh(box(1.4, 0.06, 0.6), plank), 0, 0.85, 0, bench); for (const [x, z] of [[-0.62, -0.24], [0.62, -0.24], [-0.62, 0.24], [0.62, 0.24]]) at(mesh(box(0.06, 0.82, 0.06), plank), x, 0.41, z, bench);
  at(mesh(box(0.3, 0.2, 0.2), sm('#8a2a1e', 0.6)), -0.3, 0.98, 0, bench); at(mesh(box(0.2, 0.25, 0.15), sm('#3a5a3a', 0.6)), 0.35, 1.005, 0.05, bench);
  S.bulbM = new THREE.MeshStandardMaterial({ color: '#fff2d0', emissive: '#ffd890', emissiveIntensity: 3 });
  for (const x of [-1.6, 1.4]) { at(mesh(cyl(0.006, 0.006, 0.6, 4), sm('#121212', 0.5), { cast: false }), x, FY + WH2 - 0.3, 0.2, g); at(mesh(new THREE.SphereGeometry(0.06, 10, 8), S.bulbM, { cast: false }), x, FY + WH2 - 0.66, 0.2, g); }
  // the drums inside the shack (hero drums, positioned by the scene)
  S.shackDrums = [0, 1, 2, 3].map(() => { const d = makeDrum(); g.add(d); return d; });
  S.shackDrums.forEach((d, i) => d.position.set(-2.7 + i * 0.68, FY, 1.6));
  // outside: snow around, a woodpile
  for (let k = 0; k < 4; k++) at(mesh(box(1.6, 0.25, 0.5), sm('#6a5038', 0.9)), 4.5, GROUND_Y + 0.125 + k * 0.25, -1 + (k % 2) * 0.02, g);
}

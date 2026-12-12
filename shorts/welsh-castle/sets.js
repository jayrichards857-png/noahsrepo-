// Sets for the Welsh castle Short: the hillside on Mynyddislwyn above the Sirhowy valley (fields and dry-stone
// walls, bracken, sheep, forestry, the terraced village below), and the hand-built dry-stone castle, which can be
// shown at any stage of its build. 1 unit = 1 m. The castle stands at the origin, its gate facing +z (the valley).
import { THREE, mat, mesh, rbox, box, cyl, at, V, rng, clamp, lerp, mergeGeometries, shade } from './engine.js';

const sm = (c, rough = 0.8, extra = {}) => mat(c, { rough, flat: false, ...extra });
export const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const smooth = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const hash = (a, b) => { let h = (a * 374761393 + b * 668265263) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
function vnoise(x, z) { const xi = Math.floor(x), zi = Math.floor(z), fx = x - xi, fz = z - zi, u = fx * fx * (3 - 2 * fx), v = fz * fz * (3 - 2 * fz);
  return lerp(lerp(hash(xi, zi), hash(xi + 1, zi), u), lerp(hash(xi, zi + 1), hash(xi + 1, zi + 1), u), v); }

// ---------------- terrain ----------------
// The site sits on a shelf of the hillside. Behind it (-z) the hill climbs to the ridge; in front (+z) it falls
// into the valley (floor about 150 m lower at z ~ 470), and the far side of the valley rises again.
export const VALLEY_Z = 470;
export function groundH(x, z) {
  let h = -152 * smooth(45, 440, z) + 135 * smooth(520, 1050, z) + 52 * smooth(-30, -380, z);
  h += 14 * Math.sin(x * 0.006 + 0.8) * smooth(30, 160, Math.hypot(x, z)) + 6 * Math.sin(x * 0.017 + z * 0.011);
  h += (vnoise(x * 0.025, z * 0.025) - 0.5) * 7 + (vnoise(x * 0.11, z * 0.11) - 0.5) * 1.2;
  h -= 6 * Math.exp(-(((z - VALLEY_Z) / 28) ** 2));                               // the river's trough
  const r = Math.hypot(x, z - 4);
  return h * smooth(24, 70, r) + (vnoise(x * 0.4, z * 0.4) - 0.5) * 0.12 * (1 - smooth(24, 70, r));
}
// the farm track: from the site down and across the slope to the lane
export const TRACK = [V(3, 0, 9), V(6, 0, 24), V(18, 0, 46), V(44, 0, 70), V(80, 0, 92), V(130, 0, 118), V(200, 0, 150), V(270, 0, 196)];
function trackDist(x, z) { let d = 1e9; for (let i = 0; i < TRACK.length - 1; i++) { const a = TRACK[i], b = TRACK[i + 1], ab = b.clone().sub(a), t = clamp(((x - a.x) * ab.x + (z - a.z) * ab.z) / ab.lengthSq()); d = Math.min(d, Math.hypot(x - a.x - ab.x * t, z - a.z - ab.z * t)); } return d; }
const fieldOf = (x, z) => [Math.floor((x + 13) / 46), Math.floor((z + 7) / 37)];

function buildTerrain(G) {
  const NX = 230, NZ = 230, xs = [], zs = [];
  for (let i = 0; i <= NX; i++) { const u = i / NX * 2 - 1; xs.push(Math.sign(u) * Math.pow(Math.abs(u), 1.75) * 1900); }
  for (let j = 0; j <= NZ; j++) { const u = j / NZ * 2 - 1; zs.push(u < 0 ? -Math.pow(-u, 1.75) * 1300 : Math.pow(u, 1.75) * 2300); }
  const pos = [], col = [], c = new THREE.Color();
  const colorAt = (x, z, y) => {
    const [fx, fz] = fieldOf(x, z), fh = hash(fx, fz), r = Math.hypot(x, z);
    c.set(['#6f8f45', '#7a9a4c', '#64843e', '#86a252', '#6b8a40', '#7d964a'][Math.floor(fh * 6)]);
    const n = vnoise(x * 0.05, z * 0.05);
    c.offsetHSL((n - 0.5) * 0.02, 0, (n - 0.5) * 0.06);
    // rough grazing and bracken on the open hill above the fields
    const moor = smooth(-60, -150, z) + (fh < 0.18 && z < 300 ? 1 : 0) * 0.85;
    if (moor > 0) c.lerp(new THREE.Color(vnoise(x * 0.03 + 9, z * 0.03) > 0.55 ? '#93653a' : '#7c7a48'), clamp(moor) * 0.85);
    // bracken patches close to the site
    const br = vnoise(x * 0.08 + 3, z * 0.08 - 2); if (r > 22 && r < 140 && br > 0.66) c.lerp(new THREE.Color('#9a6436'), smooth(0.66, 0.74, br) * 0.8);
    // trodden earth round the castle
    const site = 1 - smooth(9, 17, Math.hypot(x, (z - 1) * 1.15)); if (site > 0) c.lerp(new THREE.Color('#7f6f4c'), site * 0.45);
    // forestry floor and the valley's damp meadows
    if (forestAt(x, z)) c.lerp(new THREE.Color('#2e3f26'), 0.8);
    c.lerp(new THREE.Color('#5d8a3e'), smooth(380, 450, z) * (1 - smooth(500, 560, z)) * 0.5);
    const td = trackDist(x, z); if (td < 2.2) c.lerp(new THREE.Color('#857254'), (1 - smooth(1.2, 2.2, td)) * 0.85);
    if (Math.abs(z - VALLEY_Z - 12 * Math.sin(x * 0.01)) < 5) c.set('#5b6e74');                         // river
    if (Math.abs(z - (VALLEY_Z - 26)) < 3.2) c.set('#55575a');                                           // valley road
    if (y > 60) c.lerp(new THREE.Color('#8a7f58'), smooth(60, 120, y) * 0.4);
    return c;
  };
  const Y = (x, z) => groundH(x, z) - (trackDist(x, z) < 2 ? 0.06 : 0);
  for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) {
    const q = [[xs[i], zs[j]], [xs[i + 1], zs[j]], [xs[i + 1], zs[j + 1]], [xs[i], zs[j + 1]]];
    for (const tri of [[0, 3, 1], [1, 3, 2]]) {
      const cx = (q[tri[0]][0] + q[tri[1]][0] + q[tri[2]][0]) / 3, cz = (q[tri[0]][1] + q[tri[1]][1] + q[tri[2]][1]) / 3;
      const cc = colorAt(cx, cz, groundH(cx, cz));
      for (const k of tri) { const [x, z] = q[k]; pos.push(x, Y(x, z), z); col.push(cc.r, cc.g, cc.b); }
    }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals();
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.96, flatShading: true });
  const terr = mesh(g, m, { cast: false }); terr.receiveShadow = true; G.add(terr);
  return terr;
}
// conifer plantation blocks (hard-edged, as forestry is) on the far slope and up behind the ridge
function forestAt(x, z) {
  if (z > 600 && z < 1250 && vnoise(x * 0.004 + 2, z * 0.004) > 0.42 && Math.abs(x) < 1500) return true;
  if (z < -170 && z > -700 && x > 120 && x < 900 && vnoise(x * 0.006, z * 0.006 + 7) > 0.38) return true;
  if (z < -220 && x < -260 && x > -1100 && vnoise(x * 0.005 + 4, z * 0.005) > 0.5) return true;
  return false;
}

// ---------------- props ----------------
export function makeSheep(R = Math.random) {
  const g = new THREE.Group(), wool = sm(['#ece6d8', '#e6dfcf', '#f1ebdf'][Math.floor(R() * 3)], 0.95), face = sm('#2a2522', 0.7), leg = sm('#2f2a26', 0.8);
  at(mesh(rbox(0.62, 0.52, 0.95, 0.16), wool), 0, 0.62, 0, g);
  const head = at(new THREE.Group(), 0, 0.78, 0.5, g);
  at(mesh(rbox(0.24, 0.26, 0.32, 0.06), face), 0, 0, 0.12, head);
  for (const s of [-1, 1]) { const e = at(mesh(rbox(0.12, 0.05, 0.06, 0.02), face), 0.15 * s, 0.05, 0.05, head); e.rotation.z = 0.4 * s; }
  at(mesh(rbox(0.3, 0.14, 0.2, 0.06), wool), 0, 0.12, 0.02, head);
  for (const [x, z] of [[-0.18, 0.3], [0.18, 0.3], [-0.18, -0.3], [0.18, -0.3]]) at(mesh(box(0.1, 0.4, 0.1), leg), x, 0.2, z, g);
  g.userData.head = head; return g;
}
export function makeWheelbarrow() {
  const g = new THREE.Group(), steel = sm('#4f7a3e', 0.5, { metal: 0.3 }), dark = sm('#2a2a2a', 0.6), handle = sm('#6a4a30', 0.8);
  const tray = new THREE.CylinderGeometry(0.62, 0.42, 0.42, 4, 1, true); tray.rotateY(Math.PI / 4); tray.scale(0.85, 1, 1.25);
  at(mesh(tray, Object.assign(steel.clone(), { side: THREE.DoubleSide })), 0, 0.62, 0.15, g);
  at(mesh(box(0.66, 0.03, 0.95), steel), 0, 0.42, 0.15, g);
  const wheel = at(new THREE.Group(), 0, 0.22, 0.85, g); at(mesh(cyl(0.22, 0.22, 0.1, 14), dark), 0, 0, 0, wheel).rotation.z = Math.PI / 2;
  for (const s of [-1, 1]) { const h = at(mesh(box(0.05, 0.05, 1.5), handle), 0.28 * s, 0.5, -0.1, g); h.rotation.x = -0.12; at(mesh(box(0.04, 0.42, 0.04), dark), 0.26 * s, 0.22, -0.2, g); }
  g.userData.wheel = wheel; return g;
}
export function makeCar(color = '#e9e9e6') {
  const g = new THREE.Group(), body = sm(color, 0.4, { metal: 0.2 }), dark = sm('#1d2228', 0.2, { metal: 0.3 }), tyre = sm('#1a1a1a', 0.85), chrome = sm('#b9bcc0', 0.3, { metal: 0.7 });
  at(mesh(rbox(1.72, 0.66, 3.9, 0.18), body), 0, 0.64, 0, g);
  at(mesh(rbox(1.58, 0.62, 2.3, 0.2), body), 0, 1.2, -0.3, g);
  at(mesh(rbox(1.62, 0.46, 2.1, 0.14), dark), 0, 1.22, -0.3, g);
  const ws = at(mesh(box(1.42, 0.52, 0.04), dark), 0, 1.16, 0.86, g); ws.rotation.x = -0.6;
  const wheels = [];
  for (const [x, z] of [[-0.8, 1.25], [0.8, 1.25], [-0.8, -1.25], [0.8, -1.25]]) { const w = at(new THREE.Group(), x, 0.33, z, g); at(mesh(cyl(0.33, 0.33, 0.24, 14), tyre), 0, 0, 0, w).rotation.z = Math.PI / 2; at(mesh(cyl(0.17, 0.17, 0.26, 8), chrome), 0, 0, 0, w).rotation.z = Math.PI / 2; wheels.push(w); }
  for (const s of [-1, 1]) { at(mesh(rbox(0.32, 0.14, 0.06, 0.03), mat('#fff6dc', { emissive: '#fff1c8', ei: 0.5 })), s * 0.58, 0.74, 1.95, g); at(mesh(rbox(0.3, 0.14, 0.06, 0.03), mat('#a01d1d', { emissive: '#7a1010', ei: 0.3 })), s * 0.6, 0.82, -1.95, g); }
  at(mesh(box(1.5, 0.12, 0.08), sm('#3a3d42', 0.6)), 0, 0.42, 1.97, g); at(mesh(box(1.5, 0.12, 0.08), sm('#3a3d42', 0.6)), 0, 0.42, -1.97, g);
  const door = at(new THREE.Group(), 0.87, 0.6, 0.35, g); at(mesh(box(0.04, 0.9, 1.2), body), 0, 0.2, -0.6, door); // driver's door, hinged at its front edge
  return { g, wheels, door };
}
export function makeDigger() { // a mini excavator, only ever seen as a ghost
  const g = new THREE.Group(), y = sm('#e2b13a', 0.5), d = sm('#2a2a2a', 0.7);
  at(mesh(rbox(1.3, 0.4, 2.0, 0.1), d), 0, 0.2, 0, g);
  const top = at(new THREE.Group(), 0, 0.42, 0, g);
  at(mesh(rbox(1.2, 0.5, 1.4, 0.1), y), 0, 0.25, -0.1, top);
  at(mesh(rbox(0.9, 1.0, 0.9, 0.08), d), -0.15, 1.0, -0.2, top);
  const boom = at(new THREE.Group(), 0.3, 0.5, 0.55, top); boom.rotation.x = -0.6; at(mesh(box(0.18, 0.18, 1.6), y), 0, 0, 0.8, boom);
  const stick = at(new THREE.Group(), 0, 0, 1.6, boom); stick.rotation.x = 1.4; at(mesh(box(0.14, 0.14, 1.1), y), 0, 0, 0.55, stick);
  at(mesh(box(0.5, 0.3, 0.35), d), 0, -0.05, 1.15, stick);
  return g;
}
export function hardHat(color = '#f2c230') {
  const g = new THREE.Group(), m = sm(color, 0.45);
  at(mesh(new THREE.SphereGeometry(0.25, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2), m), 0, 0.43, 0, g).scale.set(1, 0.75, 1.05);
  at(mesh(cyl(0.29, 0.29, 0.025, 16), m), 0, 0.43, 0.02, g);
  return g;
}
export function makeNotice() { // a laminated A4 notice cable-tied to a fence post
  const g = new THREE.Group();
  at(mesh(box(0.12, 1.4, 0.12), sm('#6d5338', 0.9)), 0, 0.7, 0, g);
  const tex = canvasTex(420, 594, (c, w, h) => {
    c.fillStyle = '#fbfbf8'; c.fillRect(0, 0, w, h); c.fillStyle = '#b3201e'; c.fillRect(0, 0, w, 92);
    c.fillStyle = '#fff'; c.font = '800 40px "Playfair Display"'; c.textAlign = 'center'; c.fillText('PLANNING', w / 2, 44); c.fillText('NOTICE', w / 2, 84);
    c.fillStyle = '#222'; c.font = '600 30px "Cormorant Garamond"'; c.fillText('Town and Country Planning', w / 2, 140);
    c.fillStyle = '#9a9a9a'; for (let i = 0; i < 13; i++) c.fillRect(40, 180 + i * 28, w - 80 - (i % 3) * 40, 9);
    c.fillStyle = '#222'; c.font = '700 26px "Playfair Display"'; c.fillText('Caerphilly County Borough', w / 2, 560);
  });
  const sheet = at(mesh(new THREE.PlaneGeometry(0.3, 0.42), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.3, metalness: 0.0 }), { cast: false }), 0, 1.05, 0.065, g);
  const back = at(mesh(new THREE.PlaneGeometry(0.3, 0.42), sm('#f4f4f0', 0.4), { cast: false }), 0, 1.05, 0.063, g); back.rotation.y = Math.PI; sheet.add(back); back.position.set(0, 0, -0.002);
  return { g, sheet };
}
export function makeClipboard() {
  const g = new THREE.Group();
  at(mesh(box(0.24, 0.32, 0.015), sm('#7a5a38', 0.7)), 0, 0, 0, g);
  at(mesh(box(0.21, 0.27, 0.004), sm('#f6f4ee', 0.8)), 0, -0.015, 0.01, g);
  at(mesh(box(0.1, 0.03, 0.02), sm('#b8bcc0', 0.3, { metal: 0.7 })), 0, 0.15, 0.012, g);
  return g;
}
export function makePhone() { const g = new THREE.Group(); at(mesh(rbox(0.075, 0.15, 0.012, 0.006), sm('#16181c', 0.3)), 0, 0, 0, g); return g; }
export function oneStone(R = Math.random, col = null) {
  const g = new THREE.BoxGeometry(1, 1, 1, 1, 1, 1); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) * (1 + (R() - 0.5) * 0.18), p.getY(i) * (1 + (R() - 0.5) * 0.25), p.getZ(i) * (1 + (R() - 0.5) * 0.18));
  g.computeVertexNormals();
  const m = mesh(g, sm(col || STONE_COLS[Math.floor(R() * STONE_COLS.length)], 0.92)); m.scale.set(0.42, 0.16, 0.3); return m;
}
// Pennant sandstone, the local building stone of the south Wales valleys: blue-grey to green-grey, rusty in places
export const STONE_COLS = ['#7e8580', '#858a82', '#767c78', '#8c8b7f', '#80786a', '#6f7673', '#8f8a7a', '#7a7f74', '#938c7c', '#6b706a'];

// ---------------- the castle ----------------
export const CASTLE = { W: 14, D: 10, wallH: 2.75, th: 0.95, merlonH: 0.5, door: [1.6, 2.15], round: { x: -7, z: 5, r: 2.0, h: 4.7 }, square: { x: 7, z: -5, s: 3.3, h: 4.1 } };
export function buildCastle(root) {
  const G = at(new THREE.Group(), 0, 0, 0, root), R = rng(77);
  const stones = []; // { x, y, z, yaw, sx, sy, sz, col, ord }
  const C = CASTLE, CH = 0.17;
  const WALL_P = 0.74, TOW0 = 0.48;
  const addStone = (x, y, z, yaw, sx, sy, sz, ord) => stones.push({ x, y, z, yaw: yaw + (R() - 0.5) * 0.06, sx: sx * (0.94 + R() * 0.08), sy: sy * (0.9 + R() * 0.16), sz: sz * (0.95 + R() * 0.1), col: STONE_COLS[Math.floor(R() * STONE_COLS.length)], ord, pitch: (R() - 0.5) * 0.06, roll: (R() - 0.5) * 0.06 });
  const cores = [];
  // straight wall from (ax, az) to (bx, bz); outer side is to the left of the travel direction
  const wall = (ax, az, bx, bz, h, ord0, ord1, opts = {}) => {
    const L = Math.hypot(bx - ax, bz - az), dx = (bx - ax) / L, dz = (bz - az) / L, nx = -dz, nz = dx, yaw = Math.atan2(dx, dz) - Math.PI / 2;
    const th = opts.th ?? C.th, total = h + C.merlonH, courses = Math.round(total / CH);
    for (let c = 0; c < courses; c++) {
      const y0 = c * CH, inMerlon = y0 >= h - 0.01;
      let s = (c % 2) * 0.24 - 0.1;
      while (s < L) {
        const l = 0.34 + R() * 0.28, sc = Math.min(L, s + l), mid = (Math.max(0, s) + sc) / 2, len = sc - Math.max(0, s);
        s = sc + 0.02;
        if (len < 0.12) continue;
        if (opts.door && Math.abs(mid - L / 2) < opts.door[0] / 2 + len / 2 - 0.05 && y0 < opts.door[1]) continue;
        if (inMerlon && Math.floor((mid + 0.35) / 1.15) % 2 === 1) continue;
        if (inMerlon && opts.ruin && hash(Math.floor(mid / 1.15), 7) < opts.ruin) continue;
        const ord = lerp(ord0, ord1, (y0 + CH * 0.5) / total) + (mid / L) * 0.008 + R() * 0.004;
        for (const side of opts.single ? [-1] : [1, -1]) {
          const dep = 0.26 + R() * 0.14, off = side * (th / 2 - dep / 2 + 0.015);
          addStone(ax + dx * mid + nx * off, y0 + CH * 0.5, az + dz * mid + nz * off, yaw, len, CH * 0.92, dep, ord + (side < 0 ? 0.002 : 0));
        }
      }
    }
    // rubble core (hidden between the faces); its height follows the build
    const core = at(mesh(box(L, 1, th - 0.3), sm('#4f4f49', 0.95)), (ax + bx) / 2, 0, (az + bz) / 2, G); core.rotation.y = yaw; core.userData = { h, ord0, ord1, total, base: 0 };
    cores.push(core);
    return { L, yaw };
  };
  const hw = C.W / 2, hd = C.D / 2;
  // front wall (gate in the middle), sides, back; the outside faces away from the courtyard
  wall(hw, hd, -hw, hd, C.wallH, 0, WALL_P, { door: C.door });
  wall(-hw, hd, -hw, -hd, C.wallH, 0.02, WALL_P + 0.02, { ruin: 0.25 });
  wall(-hw, -hd, hw, -hd, C.wallH, 0.01, WALL_P + 0.01);
  wall(hw, -hd, hw, hd, C.wallH, 0.03, WALL_P + 0.03, { ruin: 0.15 });
  // round tower at the front-left corner
  { const T = C.round, total = T.h + C.merlonH, courses = Math.round(total / CH);
    for (let c = 0; c < courses; c++) {
      const y0 = c * CH, n = Math.round((2 * Math.PI * T.r) / 0.44), inM = y0 >= T.h - 0.01;
      for (let k = 0; k < n; k++) {
        const a = (k + (c % 2) * 0.5) / n * Math.PI * 2;
        if (inM && Math.floor(k / (n / 10)) % 2 === 1) continue;
        const dep = 0.3, rr = T.r - dep / 2 + 0.02, ord = lerp(TOW0, 1.0, (y0 + CH / 2) / total) + (k / n) * 0.006 + R() * 0.003;
        addStone(T.x + Math.sin(a) * rr, y0 + CH / 2, T.z + Math.cos(a) * rr, a, (2 * Math.PI * T.r) / n * 0.98, CH * 0.92, dep, ord);
      }
    }
    const core = at(mesh(cyl(T.r - 0.2, T.r - 0.2, 1, 14), sm('#4f4f49', 0.95)), T.x, 0, T.z, G); core.userData = { h: T.h, ord0: TOW0, ord1: 1.0, total, base: 0 }; cores.push(core);
    // arrow-slit look: a dark recess in the tower front
    const slit = at(mesh(box(0.14, 0.7, 0.05), sm('#1d1c1a', 0.9), { cast: false }), T.x + Math.sin(0.5) * (T.r + 0.005), 3.0, T.z + Math.cos(0.5) * (T.r + 0.005), G); slit.rotation.y = 0.5; slit.userData.ord = 0.85; G.userData.slit = slit;
  }
  // square tower at the back-right corner
  { const T = C.square, h2 = T.s / 2;
    const pts = [[T.x - h2, T.z + h2], [T.x + h2, T.z + h2], [T.x + h2, T.z - h2], [T.x - h2, T.z - h2]];
    for (let i = 0; i < 4; i++) { const [ax, az] = pts[i], [bx, bz] = pts[(i + 1) % 4]; wall(bx, bz, ax, az, T.h, TOW0 + 0.04, 1.0, { th: 0.7, single: true }); }
    const core = at(mesh(box(T.s - 0.4, 1, T.s - 0.4), sm('#4f4f49', 0.95)), T.x, 0, T.z, G); core.userData = { h: T.h, ord0: TOW0 + 0.04, ord1: 1.0, total: T.h + C.merlonH, base: 0 }; cores.push(core);
  }
  // timber lintel over the gate: a log from one of the damaged trees
  const lintel = at(mesh(cyl(0.15, 0.16, C.door[0] + 0.9, 9), sm('#6b4f35', 0.9)), 0, C.door[1] + 0.12, hd, G); lintel.rotation.z = Math.PI / 2; lintel.userData.ord = lerp(0, WALL_P, (C.door[1] + 0.1) / (C.wallH + C.merlonH));
  // stones -> a few instanced meshes (different chunk shapes), each sorted by build order
  stones.sort((a, b) => a.ord - b.ord);
  const shapes = [0, 1, 2].map(k => { const g = new THREE.BoxGeometry(1, 1, 1, 2, 1, 1), p = g.attributes.position, RR = rng(300 + k);
    const jit = new Map(); for (let i = 0; i < p.count; i++) { const key = `${p.getX(i).toFixed(2)},${p.getY(i).toFixed(2)},${p.getZ(i).toFixed(2)}`; if (!jit.has(key)) jit.set(key, [(RR() - 0.5) * 0.12, (RR() - 0.5) * 0.18, (RR() - 0.5) * 0.1]); const j = jit.get(key); p.setXYZ(i, p.getX(i) + j[0], p.getY(i) + j[1], p.getZ(i) + j[2]); }
    g.computeVertexNormals(); return g; });
  const groups = [[], [], []]; stones.forEach((s, i) => groups[i % 3].push(s));
  const stoneMat = new THREE.MeshStandardMaterial({ roughness: 0.93, flatShading: true });
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), col = new THREE.Color();
  const IM = groups.map((list, k) => {
    const im = new THREE.InstancedMesh(shapes[k], stoneMat, list.length);
    list.forEach((s, i) => { e.set(s.pitch, s.yaw, s.roll); q.setFromEuler(e); m4.compose(V(s.x, s.y, s.z), q, V(s.sx, s.sy, s.sz)); im.setMatrixAt(i, m4); col.set(s.col); im.setColorAt(i, col); });
    im.castShadow = im.receiveShadow = true; im.userData.ords = list.map(s => s.ord); im.frustumCulled = false; G.add(im); return im;
  });
  // the courtyard: fire pit, log benches, a log store against the back wall
  const yard = at(new THREE.Group(), 0, 0, 0, G);
  const wood = sm('#6b4f35', 0.9), woodEnd = sm('#b08a5e', 0.8);
  for (let k = 0; k < 11; k++) { const a = k / 11 * Math.PI * 2, s = oneStone(R); s.position.set(1.2 + Math.cos(a) * 0.62, 0.08, -0.8 + Math.sin(a) * 0.62); s.rotation.y = a; s.scale.set(0.3, 0.16, 0.24); yard.add(s); }
  for (let k = 0; k < 4; k++) { const l = at(mesh(cyl(0.06, 0.07, 0.8, 6), sm('#3b2a1e', 0.95)), 1.2, 0.1, -0.8, yard); l.rotation.set(Math.PI / 2 - 0.25, k * 0.8, 0); }
  const benches = [[1.2, 1.2, 0], [-0.9, -0.8, Math.PI / 2], [3.3, -0.8, Math.PI / 2], [1.2, -2.9, 0]];
  for (const [x, z, r] of benches) { const b = at(mesh(cyl(0.2, 0.22, 1.9, 9), wood), x, 0.2, z, yard); b.rotation.set(0, r, Math.PI / 2); }
  for (let k = 0; k < 9; k++) { const l = at(mesh(cyl(0.12, 0.13, 1.3, 8), wood), -3.8 + (k % 3) * 0.02, 0.13 + Math.floor(k / 3) * 0.24, -4.2 + 0.0, yard); l.rotation.set(0, 0, Math.PI / 2); l.position.x = -3.6 + 0.0; l.position.z = -4.25 + (k % 3) * 0.25 - 0.25; l.position.y = 0.13 + Math.floor(k / 3) * 0.23; }
  yard.userData.ord = 0.9;
  // the dream: a glowing golden wireframe of the finished castle
  const dream = at(new THREE.Group(), 0, 0, 0, G); dream.visible = false;
  // edges are thin glowing bars (1-pixel lines vanish on a phone screen); faces are a faint additive veil
  const dEdge = new THREE.MeshBasicMaterial({ color: '#ffd36a', transparent: true, opacity: 0.95, depthWrite: false, fog: false, toneMapped: false });
  const dFace = new THREE.MeshBasicMaterial({ color: '#ffe0a0', transparent: true, opacity: 0.035, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, fog: false });
  const bars = [], zAxis = V(0, 0, 1);
  const dAdd = (geo, x, y, z, ry = 0) => { const m = at(new THREE.Mesh(geo, dFace), x, y, z, dream); m.rotation.y = ry; m.userData.noAO = true;
    const e = new THREE.EdgesGeometry(geo, 20).attributes.position, M = new THREE.Matrix4().makeRotationY(ry).setPosition(x, y, z);
    for (let i = 0; i < e.count; i += 2) { const a = V(e.getX(i), e.getY(i), e.getZ(i)), b = V(e.getX(i + 1), e.getY(i + 1), e.getZ(i + 1)), L = a.distanceTo(b), w = 0.07;
      const g = new THREE.BoxGeometry(w, w, L + w); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(zAxis, b.clone().sub(a).normalize())); g.translate((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2); g.applyMatrix4(M); bars.push(g); } };
  dAdd(new THREE.BoxGeometry(C.W, C.wallH, C.th), 0, C.wallH / 2, hd); dAdd(new THREE.BoxGeometry(C.W, C.wallH, C.th), 0, C.wallH / 2, -hd);
  dAdd(new THREE.BoxGeometry(C.th, C.wallH, C.D), -hw, C.wallH / 2, 0); dAdd(new THREE.BoxGeometry(C.th, C.wallH, C.D), hw, C.wallH / 2, 0);
  dAdd(new THREE.CylinderGeometry(C.round.r, C.round.r, C.round.h, 14), C.round.x, C.round.h / 2, C.round.z);
  dAdd(new THREE.BoxGeometry(C.square.s, C.square.h, C.square.s), C.square.x, C.square.h / 2, C.square.z);
  for (let x = -hw + 0.6; x < hw; x += 2.3) for (const z of [hd, -hd]) dAdd(new THREE.BoxGeometry(1.15, C.merlonH, C.th), x, C.wallH + C.merlonH / 2, z);
  for (let z = -hd + 0.6; z < hd; z += 2.3) for (const x of [hw, -hw]) dAdd(new THREE.BoxGeometry(C.th, C.merlonH, 1.15), x, C.wallH + C.merlonH / 2, z);
  { const bm = new THREE.Mesh(mergeGeometries(bars), dEdge); bm.userData.noAO = true; bm.renderOrder = 3; dream.add(bm); }
  dream.userData = { dEdge, dFace };
  // build progress: 0 = bare ground, 1 = finished
  const setProgress = p => {
    for (const im of IM) { const o = im.userData.ords; let lo = 0, hi = o.length; while (lo < hi) { const mid = (lo + hi) >> 1; if (o[mid] <= p) lo = mid + 1; else hi = mid; } im.count = lo; }
    for (const c of cores) { const u = c.userData, k = clamp((p - u.ord0) / (u.ord1 - u.ord0)), hh = Math.min(u.h, k * u.total) * 0.98; c.visible = hh > 0.05; c.scale.y = Math.max(0.01, hh); c.position.y = hh / 2; }
    lintel.visible = p >= lintel.userData.ord; G.userData.slit.visible = p >= G.userData.slit.userData.ord; yard.visible = p >= yard.userData.ord;
  };
  setProgress(1);
  return { G, IM, setProgress, dream, yard, lintel, count: stones.length };
}

// ---------------- the whole hillside ----------------
export function buildWorld(root) {
  const W = { root };
  W.terrain = buildTerrain(root);
  const R = rng(5);
  // field walls (dry stone) along the field edges below and around the site, with gaps for gateways
  { const geos = [], colA = new THREE.Color(), cols = [];
    const seg = (x0, z0, x1, z1) => {
      const L = Math.hypot(x1 - x0, z1 - z0), n = Math.max(1, Math.round(L / 4));
      for (let i = 0; i < n; i++) { const a = i / n, b = (i + 1) / n, xa = lerp(x0, x1, a), za = lerp(z0, z1, a), xb = lerp(x0, x1, b), zb = lerp(z0, z1, b);
        const ya = groundH(xa, za), yb = groundH(xb, zb), h = 1.05 + (R() - 0.5) * 0.25, len = Math.hypot(xb - xa, zb - za, yb - ya) + 0.05;
        const g = new THREE.BoxGeometry(0.55, h, len, 1, 1, 1); const p = g.attributes.position; for (let k = 0; k < p.count; k++) if (p.getY(k) > 0) p.setX(k, p.getX(k) * 0.62);
        g.rotateX(-Math.atan2(yb - ya, Math.hypot(xb - xa, zb - za))); g.rotateY(Math.atan2(xb - xa, zb - za)); g.translate((xa + xb) / 2, (ya + yb) / 2 + h / 2 - 0.12, (za + zb) / 2);
        const ng = g.toNonIndexed(); colA.set(STONE_COLS[Math.floor(R() * STONE_COLS.length)]).offsetHSL(0, -0.03, -0.02); for (let k = 0; k < ng.attributes.position.count; k++) cols.push(colA.r, colA.g, colA.b);
        geos.push(ng); }
    };
    for (let fx = -14; fx <= 12; fx++) for (let fz = -4; fz <= 10; fz++) {
      const x0 = fx * 46 - 13, z0 = fz * 37 - 7, wob = (k) => (hash(fx * 7 + k, fz * 3) - 0.5) * 8;
      const nearSite = (x, z) => Math.hypot(x, z) < 34 || trackDist(x, z) < 3;
      for (const [ax, az, bx, bz, k] of [[x0, z0 + wob(1), x0 + 46, z0 + wob(2), 1], [x0 + wob(3), z0, x0 + wob(4), z0 + 37, 2]]) {
        if (hash(fx * 13 + k, fz * 17) < 0.22) continue;
        if (forestAt((ax + bx) / 2, (az + bz) / 2) || (az + bz) / 2 > 395 || (az + bz) / 2 < -150) continue;
        // split around the site and the track, and leave a gateway gap
        const pts = 12; let run = null;
        for (let i = 0; i <= pts; i++) { const x = lerp(ax, bx, i / pts), z = lerp(az, bz, i / pts), gap = i === 6 && hash(fx, fz + k) < 0.5;
          if (nearSite(x, z) || gap) { if (run && run.length > 1) seg(run[0][0], run[0][1], run[run.length - 1][0], run[run.length - 1][1]); run = null; continue; }
          (run = run || []).push([x, z]); }
        if (run && run.length > 1) seg(run[0][0], run[0][1], run[run.length - 1][0], run[run.length - 1][1]);
      }
    }
    const g = mergeGeometries(geos); g.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3));
    W.fieldWalls = mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, flatShading: true })); root.add(W.fieldWalls);
  }
  // forestry: dark conifers, instanced
  { const cone = new THREE.ConeGeometry(2.4, 11, 6); cone.translate(0, 5.5, 0); const spots = [];
    for (let i = 0; i < 9000 && spots.length < 4200; i++) { const x = (R() - 0.5) * 3000, z = -750 + R() * 2100; if (forestAt(x, z)) spots.push([x, z, 0.75 + R() * 0.5]); }
    const im = new THREE.InstancedMesh(cone, new THREE.MeshStandardMaterial({ color: '#2f4a32', roughness: 0.95, flatShading: true }), spots.length), m4 = new THREE.Matrix4(), c = new THREE.Color();
    spots.forEach(([x, z, s], i) => { m4.makeScale(s, s * (0.9 + R() * 0.3), s); m4.setPosition(x, groundH(x, z) - 0.5, z); im.setMatrixAt(i, m4); c.set(R() < 0.5 ? '#2f4a32' : '#365438').offsetHSL(0, 0, (R() - 0.5) * 0.05); im.setColorAt(i, c); });
    im.castShadow = true; root.add(im); W.forest = im; }
  // broadleaf trees along the valley, in hedgerows and a few windswept thorns on the hill
  { const geos = [], cols = [], c = new THREE.Color();
    const tree = (x, z, s, thorn = false) => { const y = groundH(x, z);
      const tr = new THREE.CylinderGeometry(0.18 * s, 0.26 * s, 2.4 * s, 5).translate(x, y + 1.2 * s, z).toNonIndexed(); geos.push(tr); c.set('#5a4636'); for (let k = 0; k < tr.attributes.position.count; k++) cols.push(c.r, c.g, c.b);
      for (let k = 0; k < (thorn ? 2 : 3); k++) { const b = new THREE.IcosahedronGeometry((thorn ? 1.0 : 1.7) * s * (0.8 + R() * 0.4), 0); b.scale(1, thorn ? 0.6 : 0.85, 1); b.translate(x + (R() - 0.5) * 1.6 * s + (thorn ? 0.8 * s : 0), y + (thorn ? 2.0 : 3.0) * s + R() * s, z + (R() - 0.5) * 1.6 * s); const nb = b.index ? b.toNonIndexed() : b; geos.push(nb); c.set(['#4d6e35', '#587a3a', '#46652f', '#617f3f'][Math.floor(R() * 4)]); for (let q = 0; q < nb.attributes.position.count; q++) cols.push(c.r, c.g, c.b); } };
    for (let i = 0; i < 1300; i++) { const x = (R() - 0.5) * 1800, z = 300 + R() * 330; if (Math.abs(z - VALLEY_Z) < 7) continue; if (R() < 0.6 || (z > 430 && z < 520)) tree(x, z, 1 + R() * 0.8); }
    for (let i = 0; i < 260; i++) { const fx = Math.floor((R() - 0.5) * 26), fz = Math.floor(R() * 9) - 3; const x = fx * 46 - 13 + R() * 46, z = fz * 37 - 7; if (Math.hypot(x, z) > 45 && !forestAt(x, z)) tree(x, z, 0.8 + R() * 0.5); }
    for (const [x, z] of [[-26, -18], [31, -9], [-38, 22], [24, 30]]) tree(x, z, 0.85, true);
    const g = mergeGeometries(geos); g.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3)); g.computeVertexNormals();
    W.trees = mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, flatShading: true })); root.add(W.trees); }
  // bracken and tussocks round the site (for close shots)
  { const geo = new THREE.ConeGeometry(0.35, 0.55, 5); geo.translate(0, 0.25, 0); const spots = [];
    for (let i = 0; i < 4000 && spots.length < 1500; i++) { const a = R() * Math.PI * 2, r = 12 + Math.pow(R(), 1.4) * 70, x = Math.cos(a) * r, z = Math.sin(a) * r * 0.9; if (trackDist(x, z) < 2.5) continue; spots.push([x, z, R()]); }
    const im = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ roughness: 1, flatShading: true }), spots.length), m4 = new THREE.Matrix4(), c = new THREE.Color(), q = new THREE.Quaternion(), e = new THREE.Euler();
    spots.forEach(([x, z, r], i) => { const br = vnoise(x * 0.08 + 3, z * 0.08 - 2) > 0.6; const s = br ? 1.1 + r * 0.8 : 0.5 + r * 0.6; e.set((R() - 0.5) * 0.3, R() * 3, (R() - 0.5) * 0.3); q.setFromEuler(e); m4.compose(V(x, groundH(x, z) - 0.05, z), q, V(s, s * (br ? 1.1 : 0.7), s)); im.setMatrixAt(i, m4); c.set(br ? ['#9a6436', '#8a5a30', '#a8703c'][Math.floor(r * 3)] : ['#6f8a45', '#7d9650', '#5f7a3c'][Math.floor(r * 3)]); im.setColorAt(i, c); });
    im.castShadow = true; im.receiveShadow = true; root.add(im); W.tufts = im; }
  // sheep in the fields
  W.sheep = [];
  for (const [x, z, yaw] of [[-34, 40, 0.6], [-30, 47, 2.2], [-41, 51, -0.4], [38, 52, 1.0], [45, 60, -2.0], [52, 48, 0.3], [-60, 88, 1.5], [-70, 95, -1.1], [70, 110, 2.6], [12, 120, 0.2], [-15, 140, -2.4], [95, 75, 1.2], [-95, 30, 0.9], [-105, 38, -1.7], [120, 30, 2.0], [-20, -60, 1.0], [26, -70, -0.6], [-46, -40, 2.8], [140, 160, 0.4], [-150, 130, -1.4]]) {
    const s = makeSheep(R); s.position.set(x, groundH(x, z), z); s.rotation.y = yaw; root.add(s); W.sheep.push(s); }
  // the village in the valley: terraced rows stepped along the hillside, slate roofs, chimneys, windows that light up
  { const geos = [], cols = [], winGeos = [], c = new THREE.Color(), push = (g, hex) => { const n = g.toNonIndexed(); geos.push(n); c.set(hex); for (let k = 0; k < n.attributes.position.count; k++) cols.push(c.r, c.g, c.b); };
    const WALLS = ['#d8d2c2', '#cfc6b2', '#e6e0d0', '#b9b2a2', '#d9cfb8', '#c9c9c2', '#e2dccb', '#a59e8f', '#d6cbb0', '#c4c9cc'];
    for (const [z, x0, x1] of [[372, -520, 120], [390, -440, 260], [408, -560, 60], [424, -300, 330], [500, -380, 200], [516, -260, 340]]) {
      for (let x = x0; x < x1; x += 5.2) {
        if (hash(Math.round(x), z) < 0.04) continue;
        const y = groundH(x, z) - 0.6, h = 6.2, d = 8;
        const wc = WALLS[Math.floor(hash(Math.round(x * 3), z) * WALLS.length)];
        push(new THREE.BoxGeometry(5.1, h, d).translate(x, y + h / 2, z), wc);
        const roof = new THREE.CylinderGeometry(0.01, 4.6, 2.6, 4, 1); roof.rotateY(Math.PI / 4); roof.scale(5.2 / 6.5, 1, d * 1.15 / 6.5); roof.translate(x, y + h + 1.3, z); push(roof, '#4b525c');
        if (hash(Math.round(x), z + 5) < 0.6) push(new THREE.BoxGeometry(0.7, 1.4, 0.7).translate(x + 2.2, y + h + 2.2, z), '#7a6a5c');
        for (const zz of [z + d / 2 + 0.09, z - d / 2 - 0.09]) for (const [wx, wy] of [[-1.2, 1.6], [1.2, 1.6], [-1.2, 4.4], [1.2, 4.4]]) { const wg = new THREE.PlaneGeometry(1.0, 1.1); if (zz < z) wg.rotateY(Math.PI); wg.translate(x + wx, y + wy, zz); winGeos.push(wg); }
      }
    }
    const g = mergeGeometries(geos); g.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3)); g.computeVertexNormals();
    W.village = mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85, flatShading: true })); root.add(W.village);
    W.winMat = new THREE.MeshStandardMaterial({ color: '#2b2f36', roughness: 0.3, emissive: '#ffcf7a', emissiveIntensity: 0, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
    W.windows = mesh(mergeGeometries(winGeos), W.winMat, { cast: false }); root.add(W.windows); }
  // blocky clouds, as in the channel's avatar
  W.clouds = [];
  { const cm = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 1, emissive: '#ffffff', emissiveIntensity: 0.25 });
    for (let i = 0; i < 26; i++) { const g = new THREE.Group(); const n = 2 + Math.floor(R() * 3);
      for (let k = 0; k < n; k++) at(mesh(rbox(40 + R() * 50, 14 + R() * 12, 30 + R() * 30, 5), cm, { cast: false }), k * 32 - n * 14 + R() * 10, R() * 8, (R() - 0.5) * 20, g);
      const a = R() * Math.PI * 2, r = 600 + R() * 1500; g.position.set(Math.cos(a) * r, 240 + R() * 200, Math.sin(a) * r * 0.9 + 200); g.rotation.y = R() * 3; g.userData.noAO = true; root.add(g); W.clouds.push(g); } }
  W.castle = buildCastle(root);
  // the stone heap he works from, and the rocky outcrop up the slope he collects from
  W.heap = new THREE.Group(); { const RR = rng(19); for (let i = 0; i < 70; i++) { const s = oneStone(RR); const a = RR() * Math.PI * 2, r = Math.pow(RR(), 0.7) * 1.6; s.position.set(9.6 + Math.cos(a) * r, 0.08 + (1.6 - r) * 0.28 * RR(), 8.2 + Math.sin(a) * r); s.rotation.set((RR() - 0.5) * 0.6, RR() * 3, (RR() - 0.5) * 0.6); W.heap.add(s); } root.add(W.heap); }
  W.outcrop = new THREE.Group(); { const RR = rng(23); for (let i = 0; i < 46; i++) { const big = i < 12; const s = oneStone(RR); const x = -26 + (RR() - 0.5) * 9, z = -21 + (RR() - 0.5) * 5; s.position.set(x, groundH(x, z) + (big ? 0.35 : 0.1), z); s.scale.multiplyScalar(big ? 3.2 + RR() * 2 : 1); s.rotation.set((RR() - 0.5) * 0.8, RR() * 3, (RR() - 0.5) * 0.8); W.outcrop.add(s); } root.add(W.outcrop); }
  return W;
}

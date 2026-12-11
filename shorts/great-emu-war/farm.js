// 1932 Western Australian wheatbelt farm: red soil, a dirt road, a fenced wheat paddock, a homestead with a veranda,
// a windmill and tank, a farm dam, gum trees and saltbush. Everything sits on y = 0.
import { THREE, mat, mesh, box, rbox, cyl, at, shade, rng, V, mergeGeometries, clamp, lerp } from './engine.js';

const R = rng(1932);
export const FIELD = { x0: -70, x1: 70, z0: -70, z1: -5.4 };
export const FENCE_Z = -4.6;
export const TREES = [[-34, 9, 1.3], [-13, 30, 1.2], [6, 16, 1.0], [24, 40, 1.4], [48, 14, 1.1], [-46, 30, 1.25], [62, 30, 1.2], [-60, 6, 1.1], [52, -82, 1.4], [-20, -84, 1.3], [10, -90, 1.5], [90, -40, 1.2], [112, 32, 1.3], [140, -70, 1.5], [-90, -30, 1.3]];
export const BREAK = { a: 18, b: 21, c: 24 };       // fence posts around the break
export const DAM = { x: 34, z: 27, r: 7 };
const noise = (x, z) => Math.sin(x * 0.045 + 1.3) * Math.cos(z * 0.05 - 0.7) + 0.5 * Math.sin(x * 0.11 + z * 0.07) + 0.25 * Math.sin(x * 0.23 - z * 0.19 + 2);

function canvasTex(w, h, draw, rep = [1, 1]) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]);
  t.anisotropy = 4; return t;
}

export function buildFarm(scene) {
  const farm = new THREE.Group(); scene.add(farm);
  // ---------- ground ----------
  {
    const g = new THREE.PlaneGeometry(760, 760, 150, 150); g.rotateX(-Math.PI / 2);
    const p = g.attributes.position, col = [], c = new THREE.Color();
    const soil = new THREE.Color('#b86a40'), grass = new THREE.Color('#c2a669'), straw = new THREE.Color('#bf9a52'), dirt = new THREE.Color('#a85c36');
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), z = p.getZ(i), n = noise(x, z);
      const far = clamp((Math.hypot(x * 0.8, z) - 150) / 200);
      p.setY(i, far * (n * 3.2 + 1.5) - 0.02);
      const inField = x > FIELD.x0 - 1 && x < FIELD.x1 + 1 && z > FIELD.z0 - 1 && z < FIELD.z1 + 0.3;
      c.copy(soil).lerp(grass, clamp(0.45 + n * 0.35)).lerp(dirt, clamp(-n * 0.4));
      if (inField) c.copy(straw).lerp(grass, 0.15 + 0.1 * n);
      col.push(c.r, c.g, c.b);
    }
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals();
    const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, flatShading: true });
    const ground = mesh(g, m, { cast: false }); farm.add(ground);
  }
  // ---------- road with wheel ruts ----------
  {
    const road = mesh(new THREE.PlaneGeometry(800, 6.2), mat('#c99266', { rough: 1 }), { cast: false }); road.rotation.x = -Math.PI / 2; road.position.y = 0.012; farm.add(road);
    for (const z of [-1.6, -0.1, 1.4]) { const r = mesh(new THREE.PlaneGeometry(800, 0.45), mat('#b67d52', { rough: 1 }), { cast: false }); r.rotation.x = -Math.PI / 2; r.position.set(0, 0.016, z); farm.add(r); }
  }
  // ---------- wheat (instanced tufts; sway happens in the vertex shader) ----------
  const wheat = (() => {
    const parts = [];
    const stalkC = new THREE.Color('#c9a24f'), headC = new THREE.Color('#e3c067'), leafC = new THREE.Color('#b99245');
    const colorize = (g, c) => { g = g.index ? g.toNonIndexed() : g; const n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) c.toArray(a, i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); g.deleteAttribute('uv'); return g; };
    for (let k = 0; k < 3; k++) {
      const a = (k / 3) * Math.PI * 2 + 0.4, rr = 0.06, h = 0.86 + k * 0.05;
      const s = new THREE.CylinderGeometry(0.007, 0.011, h, 3); s.translate(0, h / 2, 0);
      const lean = new THREE.Matrix4().makeRotationAxis(V(Math.sin(a), 0, -Math.cos(a)).normalize(), 0.08);
      s.applyMatrix4(lean); s.translate(Math.cos(a) * rr, 0, Math.sin(a) * rr);
      const hd = new THREE.OctahedronGeometry(0.03, 0); hd.scale(0.9, 2.7, 0.9);
      const top = V(0, h, 0).applyMatrix4(lean); hd.translate(top.x + Math.cos(a) * rr, top.y + 0.06, top.z + Math.sin(a) * rr);
      parts.push(colorize(s, stalkC), colorize(hd, headC));
    }
    const lf = new THREE.PlaneGeometry(0.05, 0.42); lf.translate(0, 0.21, 0); lf.rotateZ(0.5); lf.translate(0.02, 0.1, 0);
    parts.push(colorize(lf, leafC));
    const geo = mergeGeometries(parts); geo.computeVertexNormals();
    const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85, flatShading: true, side: THREE.DoubleSide });
    const uTime = { value: 0 };
    m.onBeforeCompile = sh => {
      sh.uniforms.uTime = uTime;
      sh.vertexShader = 'uniform float uTime;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
        float hk = clamp(position.y / 0.95, 0.0, 1.0); hk *= hk;
        vec2 ip = vec2(instanceMatrix[3][0], instanceMatrix[3][2]);
        float w = sin(uTime * 1.7 + ip.x * 0.31 + ip.y * 0.17) + 0.5 * sin(uTime * 2.9 + ip.x * 0.7 - ip.y * 0.4);
        transformed.x += w * 0.045 * hk; transformed.z += cos(uTime * 1.3 + ip.x * 0.2) * 0.025 * hk;`);
    };
    // jittered grid: dense where the camera gets close, sparse further out
    const hot = [[-15, 15, -26, FIELD.z1], [-13, 9, -32, -8], [11, 31, -16, FIELD.z1]];
    const isHot = (x, z) => hot.some(([a, b, c, d]) => x > a && x < b && z > c && z < d);
    const pts = [];
    for (let z = FIELD.z1 - 0.2; z > FIELD.z0; ) {
      const zs = z > -40 ? 0.55 : 1.0;
      for (let x = FIELD.x0; x < FIELD.x1; ) {
        const hotHere = isHot(x, z), xs = hotHere ? 0.42 : zs * 1.25;
        pts.push([x + (R() - 0.5) * xs * 0.8, z + (R() - 0.5) * (hotHere ? 0.42 : zs) * 0.8, R() * Math.PI * 2, 0.85 + R() * 0.3]);
        x += xs;
      }
      z -= isHot(0, z) || isHot(20, z) ? 0.42 : zs;
    }
    const im = new THREE.InstancedMesh(geo, m, pts.length); im.receiveShadow = true; im.castShadow = false; im.userData.noAO = true; im.frustumCulled = false;
    const mm = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), sv = V(1, 1, 1);
    const set = (i, bend = 0, dir = 0) => {
      const [x, z, ry, s] = pts[i];
      e.set(0, ry, 0); q.setFromEuler(e);
      if (bend) { const bq = new THREE.Quaternion().setFromAxisAngle(V(Math.cos(dir), 0, -Math.sin(dir)), bend); q.premultiply(bq); }
      sv.set(s, s * (1 - 0.1 * Math.min(1, bend)), s); mm.compose(V(x, 0, z), q, sv); im.setMatrixAt(i, mm);
    };
    pts.forEach((_, i) => set(i));
    farm.add(im);
    return { im, pts, set, uTime, dirty: new Set() };
  })();

  // ---------- fence ----------
  const postM = mat('#7d6a55', { rough: 0.95 }), wireM = mat('#4b4d50', { rough: 0.4, metal: 0.6 });
  const post = (x, z, parent = farm) => { const g = at(new THREE.Group(), x, 0, z, parent); at(mesh(rbox(0.11, 1.25, 0.11, 0.02), postM), 0, 0.6, 0, g); return g; };
  const WIRE_H = [0.38, 0.7, 1.02];
  const staticWire = (x0, x1, y, z) => { const w = mesh(new THREE.CylinderGeometry(0.007, 0.007, x1 - x0, 4), wireM, { cast: false }); w.rotation.z = Math.PI / 2; w.position.set((x0 + x1) / 2, y, z); farm.add(w); };
  for (let x = -72; x <= 72; x += 3) if (x !== BREAK.a + 0 && x !== BREAK.b && x !== BREAK.c) post(x, FENCE_Z);
  for (const y of WIRE_H) { staticWire(-72, BREAK.a, y, FENCE_Z); staticWire(BREAK.c, 72, y, FENCE_Z); }
  // the section the emus break: three posts and wires drawn as polylines
  const brk = { posts: [post(BREAK.a, FENCE_Z), post(BREAK.b, FENCE_Z), post(BREAK.c, FENCE_Z)], wires: [] };
  const segGeo = new THREE.CylinderGeometry(0.007, 0.007, 1, 4);
  const makeLine = n => { const segs = []; for (let i = 0; i < n; i++) { const s = mesh(segGeo, wireM, { cast: false }); farm.add(s); segs.push(s); } return segs; };
  const up = V(0, 1, 0), tmp = V(0, 0, 0);
  const drawLine = (segs, pts) => {
    segs.forEach((s, i) => {
      if (i >= pts.length - 1) { s.visible = false; return; }
      const a = pts[i], b = pts[i + 1]; tmp.subVectors(b, a); const L = tmp.length();
      s.visible = L > 1e-4; s.position.copy(a).add(b).multiplyScalar(0.5); s.scale.set(1, L, 1);
      s.quaternion.setFromUnitVectors(up, tmp.normalize());
    });
  };
  for (const y of WIRE_H) brk.wires.push({ y, left: makeLine(6), right: makeLine(6), far: makeLine(1) });
  brk.draw = drawLine; brk.WIRE_H = WIRE_H;

  // ---------- homestead ----------
  const boards = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#eadfc4'; c.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 32) { c.fillStyle = 'rgba(90,70,40,0.25)'; c.fillRect(0, y, w, 3); c.fillStyle = 'rgba(255,255,255,0.25)'; c.fillRect(0, y + 3, w, 2); } }, [3, 1.2]);
  const corr = canvasTex(64, 64, (c, w, h) => { const g = c.createLinearGradient(0, 0, w, 0); g.addColorStop(0, '#8e9497'); g.addColorStop(0.5, '#c4c9cb'); g.addColorStop(1, '#8e9497'); c.fillStyle = g; c.fillRect(0, 0, w, h); }, [40, 1]);
  {
    const H = at(new THREE.Group(), -20, 0, 18, farm);
    const wallM = new THREE.MeshStandardMaterial({ map: boards, roughness: 0.9 });
    for (let x = -4.5; x <= 4.5; x += 1.5) for (let z = -3.5; z <= 3.5; z += 1.75) at(mesh(box(0.22, 0.45, 0.22), mat('#6b5a48')), x, 0.22, z, H);
    at(mesh(box(10.4, 0.12, 8.4), mat('#8a6b4c')), 0, 0.5, 0, H);
    at(mesh(box(10, 2.7, 8), wallM), 0, 1.91, 0, H);
    const roofG = new THREE.ConeGeometry(1, 1, 4, 1); roofG.rotateY(Math.PI / 4); roofG.scale(11.6 / Math.SQRT2 * 1.0, 2.4, 9.6 / Math.SQRT2);
    at(mesh(roofG, new THREE.MeshStandardMaterial({ color: '#b8bec1', map: corr, roughness: 0.45, metalness: 0.55, flatShading: true })), 0, 3.25 + 1.2, 0, H);
    at(mesh(box(0.7, 1.8, 0.7), mat('#9b4a33', { rough: 0.9 })), 2.6, 4.3, 1.2, H);
    const glass = mat('#2c3a46', { rough: 0.1, metal: 0.4 }), trim = mat('#f3efe4'), doorM = mat('#3f5e46');
    for (const x of [-3, 3]) { at(mesh(box(1.3, 1.4, 0.08), trim), x, 2.0, -4.02, H); at(mesh(box(1.1, 1.2, 0.1), glass), x, 2.0, -4.04, H); at(mesh(box(1.1, 0.06, 0.12), trim), x, 2.0, -4.06, H); }
    at(mesh(box(1.1, 2.1, 0.1), doorM), 0, 1.6, -4.04, H);
    for (const z of [-1.5, 1.5]) for (const s of [-1, 1]) { at(mesh(box(0.08, 1.3, 1.2), trim), 5.02 * s, 2.0, z, H); at(mesh(box(0.1, 1.1, 1.0), glass), 5.04 * s, 2.0, z, H); }
    // veranda
    at(mesh(box(10.4, 0.12, 2.6), mat('#7f6247')), 0, 0.5, -5.3, H);
    for (const x of [-5, -1.7, 1.7, 5]) at(mesh(box(0.14, 2.45, 0.14), trim), x, 1.78, -6.45, H);
    const vr = at(mesh(box(10.8, 0.06, 2.9), new THREE.MeshStandardMaterial({ color: '#b8bec1', map: corr, roughness: 0.45, metalness: 0.55 })), 0, 3.1, -5.35, H); vr.rotation.x = -0.2;
    for (let i = 0; i < 3; i++) at(mesh(box(1.6, 0.15, 0.35), mat('#7f6247')), 0, 0.42 - i * 0.15, -6.75 - i * 0.33, H);
    for (const x of [-4.2, -2.9, 2.9, 4.2]) at(mesh(box(1.2, 0.06, 0.06), trim), x, 1.1, -6.5, H);
    // tank on a stand, the farmer's chair
    const T = at(new THREE.Group(), -27.2, 0, 14, farm);
    for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) at(mesh(box(0.18, 1.3, 0.18), mat('#6b5a48')), x, 0.65, z, T);
    at(mesh(box(2.8, 0.15, 2.8), mat('#6b5a48')), 0, 1.35, 0, T);
    const tg = new THREE.CylinderGeometry(1.3, 1.3, 2.2, 40, 4, false); const tp = tg.attributes.position;
    for (let i = 0; i < tp.count; i++) { const x = tp.getX(i), z = tp.getZ(i), a = Math.atan2(z, x), r = Math.hypot(x, z); if (r > 0.5) { const k = 1 + 0.018 * Math.cos(a * 20); tp.setX(i, x * k); tp.setZ(i, z * k); } }
    tg.computeVertexNormals();
    at(mesh(tg, mat('#bcc2c4', { rough: 0.4, metal: 0.6, flat: false })), 0, 2.53, 0, T);
    at(mesh(new THREE.ConeGeometry(1.36, 0.35, 40), mat('#aab0b2', { rough: 0.4, metal: 0.6 })), 0, 3.8, 0, T);
  }
  // ---------- windmill ----------
  const windmill = (() => {
    const W = at(new THREE.Group(), -9, 0, 21, farm), steel = mat('#9aa3a6', { rough: 0.45, metal: 0.6 });
    const Ht = 9, b0 = 1.2, b1 = 0.3;
    for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
      const a = V(sx * b0, 0, sz * b0), b = V(sx * b1, Ht, sz * b1), d = b.clone().sub(a);
      const l = at(mesh(new THREE.CylinderGeometry(0.04, 0.05, d.length(), 5), steel), (a.x + b.x) / 2, Ht / 2, (a.z + b.z) / 2, W);
      l.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize());
    }
    for (let y = 1.5; y < Ht; y += 2) { const w = lerp(b0, b1, y / Ht) * 2; for (const r of [0, Math.PI / 2]) { const g = at(new THREE.Group(), 0, y, 0, W); g.rotation.y = r; for (const s of [-1, 1]) at(mesh(box(w, 0.04, 0.04), steel), 0, 0, s * w / 2, g); } }
    const top = at(new THREE.Group(), 0, Ht + 0.3, 0, W); top.rotation.y = -0.4;
    at(mesh(rbox(0.5, 0.5, 0.9, 0.08), steel), 0, 0, 0, top);
    const vane = at(mesh(box(0.04, 1.2, 2.2), mat('#d9dcdc', { rough: 0.5, metal: 0.4 })), 0, 0.2, -2.2, top);
    at(mesh(box(0.05, 0.05, 1.6), steel), 0, 0, -1.0, top);
    const wheel = at(new THREE.Group(), 0, 0, 0.6, top);
    at(mesh(cyl(0.18, 0.18, 0.2, 10), steel), 0, 0, 0, wheel).rotation.x = Math.PI / 2;
    for (let i = 0; i < 18; i++) {
      const g = at(new THREE.Group(), 0, 0, 0, wheel); g.rotation.z = (i / 18) * Math.PI * 2;
      const bl = at(mesh(box(0.34, 1.35, 0.02), mat('#dfe3e4', { rough: 0.5, metal: 0.5 })), 0, 1.05, 0, g); bl.rotation.y = 0.5;
    }
    const ring = at(mesh(new THREE.TorusGeometry(1.72, 0.025, 4, 36), steel), 0, 0, 0, wheel);
    return wheel;
  })();
  // ---------- dam: water with a horseshoe of dug-out earth on the far side ----------
  {
    const w = mesh(new THREE.CircleGeometry(DAM.r, 32), new THREE.MeshStandardMaterial({ color: '#6c8079', roughness: 0.12, metalness: 0.25 }), { cast: false });
    w.rotation.x = -Math.PI / 2; w.position.set(DAM.x, 0.03, DAM.z); farm.add(w);
    const bank = mesh(new THREE.TorusGeometry(DAM.r + 1.6, 1.3, 6, 24, Math.PI * 1.1), mat('#a35b35', { rough: 1 }));
    bank.rotation.x = -Math.PI / 2; bank.scale.set(1, 1, 0.45); bank.rotation.z = 0.25; bank.position.set(DAM.x, 0, DAM.z); farm.add(bank);
    const mud = mesh(new THREE.RingGeometry(DAM.r, DAM.r + 0.7, 32), mat('#8c5534', { rough: 1 }), { cast: false }); mud.rotation.x = -Math.PI / 2; mud.position.set(DAM.x, 0.02, DAM.z); farm.add(mud);
  }
  // ---------- gum trees, saltbush ----------
  const bark = mat('#d8d1c4', { rough: 0.8 }), barkD = mat('#b9ae9c', { rough: 0.8 }), leafA = mat('#7b8c58', { rough: 0.9 }), leafB = mat('#6a7b4c', { rough: 0.9 });
  const gum = (x, z, s) => {
    const g = at(new THREE.Group(), x, 0, z, farm); g.rotation.y = R() * 6;
    const t = at(mesh(cyl(0.18 * s, 0.32 * s, 5 * s, 7), bark), 0, 2.5 * s, 0, g); t.rotation.z = 0.06;
    for (let i = 0; i < 4; i++) {
      const a = (i / 4) * Math.PI * 2 + R(), br = at(new THREE.Group(), 0, (4 + R() * 1.2) * s, 0, g); br.rotation.set(0, a, 0.7 + R() * 0.3);
      at(mesh(cyl(0.06 * s, 0.12 * s, 3 * s, 5), i % 2 ? bark : barkD), 0, 1.4 * s, 0, br);
      for (let k = 0; k < 3; k++) { const c = at(mesh(new THREE.IcosahedronGeometry((0.9 + R() * 0.7) * s, 0), k % 2 ? leafA : leafB), (R() - 0.5) * 1.6 * s, (2.8 + R() * 0.8) * s, (R() - 0.5) * 1.6 * s, br); c.scale.y = 0.55; }
    }
  };
  for (const [x, z, s] of TREES) gum(x, z, s);
  {
    const sb = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), mat('#8d9a76', { rough: 1 }), 700); sb.castShadow = true; sb.receiveShadow = true;
    const mm = new THREE.Matrix4(); let n = 0;
    while (n < 700) {
      const x = -200 + R() * 400, z = -160 + R() * 320;
      if (x > FIELD.x0 - 3 && x < FIELD.x1 + 3 && z > FIELD.z0 - 3 && z < 0) continue;
      if (Math.abs(z) < 5 || Math.hypot(x + 20, z - 18) < 12 || Math.hypot(x - DAM.x, z - DAM.z) < 14) continue;
      if (x > 55 && z > -52 && z < 48) continue; // where the herd runs and the truck gives chase
      const s = 0.35 + R() * 0.45; mm.compose(V(x, s * 0.35, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, R() * 6, 0)), V(s * 1.3, s * 0.75, s * 1.3)); sb.setMatrixAt(n++, mm);
    }
    farm.add(sb);
  }
  return { farm, wheat, brk, windmill };
}

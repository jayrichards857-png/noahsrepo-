// Sets for "The Pig War" (San Juan Island, 1859-1872): the south end of San Juan Island (Lyman Cutlar's claim and potato
// patch, the Hudson's Bay Company's Belle Vue farm, Pickett's camp and redoubt on the ridge, the company wharf on Griffin
// Bay), British steam frigates, a frigate's gun deck, the Royal Marines' English Camp on Garrison Bay, the Kaiser's study
// in Berlin, and a map of the Salish Sea. Each set is its own group, shown one at a time, with the height of its ground.
import { THREE, rng, V, mat, mesh, box, cyl, rbox, at, mergeGeometries, shade } from './engine.js';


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

// ================= TEXTURES =================
export const TEX = {};
function makeTextures() {
  const r = rng(1859);
  TEX.logs = canvasTex(256, 256, (g, w, h) => { for (let y = 0; y < h; y += 32) { const v = r(); const gr = g.createLinearGradient(0, y, 0, y + 32); gr.addColorStop(0, `rgb(${62 + v * 20},${46 + v * 14},${32 + v * 10})`); gr.addColorStop(0.5, `rgb(${112 + v * 24},${84 + v * 18},${56 + v * 12})`); gr.addColorStop(1, `rgb(${50 + v * 16},${38 + v * 12},${26 + v * 8})`); g.fillStyle = gr; g.fillRect(0, y, w, 32); g.fillStyle = 'rgba(200,190,170,0.35)'; g.fillRect(0, y + 29, w, 3); }
    speck(g, w, h, 600, ['rgba(30,20,12,0.3)'], r, 1, 4); }, [2, 1]);
  TEX.planks = canvasTex(256, 256, (g, w, h) => { for (let x = 0; x < w; x += 32) { const v = r(); g.fillStyle = `rgb(${150 + v * 26},${120 + v * 20},${84 + v * 14})`; g.fillRect(x, 0, 31, h); g.fillStyle = 'rgba(30,20,10,0.55)'; g.fillRect(x + 31, 0, 1, h);
      for (let y = 0; y < h; y += 96 + r() * 60) g.fillRect(x, y, 31, 1); } speck(g, w, h, 500, ['rgba(30,20,12,0.2)'], r, 1, 3); }, [4, 4]);
  TEX.panel = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#4a2e1e'; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 128) for (let y = 0; y < h; y += 128) { g.strokeStyle = 'rgba(20,10,4,0.6)'; g.lineWidth = 6; g.strokeRect(x + 14, y + 14, 100, 100); g.strokeStyle = 'rgba(160,110,70,0.3)'; g.lineWidth = 2; g.strokeRect(x + 20, y + 20, 88, 88); }
    speck(g, w, h, 600, ['rgba(20,10,4,0.2)', 'rgba(180,130,80,0.08)'], r, 1, 3); }, [4, 2]);
  TEX.clap = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#ece6d8'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 16) { g.fillStyle = 'rgba(60,50,40,0.22)'; g.fillRect(0, y + 13, w, 3); } speck(g, w, h, 600, ['rgba(60,46,32,0.12)'], r, 1, 3); }, [2, 2]);
  TEX.ripple = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h); for (let i = 0; i < 900; i++) { const x = r() * w, y = r() * h, l = 10 + r() * 40; g.fillStyle = `rgba(${r() < 0.5 ? '255,255,255' : '150,170,180'},${0.25 + r() * 0.35})`; g.fillRect(x, y, l, 1.5 + r() * 2); } }, [40, 40]);
  TEX.grass = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h); speck(g, w, h, 9000, ['rgba(90,110,40,0.18)', 'rgba(200,190,120,0.25)', 'rgba(60,80,30,0.15)'], r, 1, 4); }, [30, 30]);
  TEX.soil = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#5a4430'; g.fillRect(0, 0, w, h); speck(g, w, h, 3000, ['rgba(30,20,12,0.35)', 'rgba(140,110,80,0.3)'], r, 1, 4); }, [3, 3]);
  const sign = (lines, bg, fg, wpx = 1024, hpx = 256) => canvasTex(wpx, hpx, (g, w, h) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); g.strokeStyle = fg; g.lineWidth = 8; g.strokeRect(14, 14, w - 28, h - 28);
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = fg; lines.forEach(([txt, size, y]) => { g.font = `700 ${size}px "Playfair Display"`; g.fillText(txt, w / 2, h * y); }); });
  TEX.hbcSign = sign([['HUDSON\u2019S BAY COMPANY', 76, 0.36], ['BELLE VUE FARM', 58, 0.7]], '#e8dcc0', '#2a1e14');
  // flags. The United States flew 33 stars from 4 July 1859; the Hudson's Bay Company flag was a red ensign with HBC in the fly
  TEX.us = canvasTex(380, 200, (g, w, h) => { for (let i = 0; i < 13; i++) { g.fillStyle = i % 2 ? '#f4efe4' : '#b8262a'; g.fillRect(0, i * h / 13, w, h / 13 + 1); } const cw = w * 0.4, ch = h * 7 / 13; g.fillStyle = '#26305a'; g.fillRect(0, 0, cw, ch);
    g.fillStyle = '#f4efe4'; const rows = [6, 5, 6, 5, 6, 5]; let n = 0; rows.forEach((k, j) => { for (let i = 0; i < k && n < 33; i++, n++) { const x = (i + (k === 5 ? 1 : 0.5)) * cw / 6.2, y = (j + 0.6) * ch / 6.3; g.beginPath(); g.arc(x, y, 4.2, 0, Math.PI * 2); g.fill(); } }); });
  const union = (g, x0, y0, w, h) => { g.fillStyle = '#26306a'; g.fillRect(x0, y0, w, h); g.save(); g.beginPath(); g.rect(x0, y0, w, h); g.clip();
    g.strokeStyle = '#f4efe4'; g.lineWidth = h * 0.2; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x0 + w, y0 + h); g.moveTo(x0 + w, y0); g.lineTo(x0, y0 + h); g.stroke();
    g.strokeStyle = '#c0242a'; g.lineWidth = h * 0.07; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x0 + w, y0 + h); g.moveTo(x0 + w, y0); g.lineTo(x0, y0 + h); g.stroke();
    g.fillStyle = '#f4efe4'; g.fillRect(x0 + w / 2 - h * 0.17, y0, h * 0.34, h); g.fillRect(x0, y0 + h / 2 - h * 0.17, w, h * 0.34);
    g.fillStyle = '#c0242a'; g.fillRect(x0 + w / 2 - h * 0.1, y0, h * 0.2, h); g.fillRect(x0, y0 + h / 2 - h * 0.1, w, h * 0.2); g.restore(); };
  TEX.union = canvasTex(400, 200, (g, w, h) => union(g, 0, 0, w, h));
  TEX.hbc = canvasTex(400, 200, (g, w, h) => { g.fillStyle = '#b8262a'; g.fillRect(0, 0, w, h); union(g, 0, 0, w / 2, h / 2); g.fillStyle = '#f4efe4'; g.font = '700 54px "Playfair Display"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('H B C', w * 0.73, h * 0.68); });
  // the arbitration award on parchment (the text is a short paraphrase, not a facsimile)
  TEX.award = canvasTex(512, 700, (g, w, h) => { g.fillStyle = '#e8dcbc'; g.fillRect(0, 0, w, h); speck(g, w, h, 1500, ['rgba(120,90,50,0.12)', 'rgba(255,250,230,0.2)'], r, 1, 5);
    g.fillStyle = '#2a1e14'; g.textAlign = 'center'; g.font = '700 40px "Playfair Display"'; g.fillText('Schiedsspruch', w / 2, 80); g.font = 'italic 600 22px "Playfair Display"'; g.fillText('Berlin, 21. Oktober 1872', w / 2, 120);
    g.strokeStyle = 'rgba(40,30,20,0.55)'; g.lineWidth = 2; for (let y = 170; y < 560; y += 26) { g.beginPath(); g.moveTo(60, y); g.lineTo(w - 60 - (y % 3) * 30, y); g.stroke(); }
    g.font = 'italic 600 20px "Playfair Display"'; g.fillText('\u2026 Haro-Kanal \u2026', w / 2, 600); });
  TEX.mapWall = canvasTex(256, 200, (g, w, h) => { g.fillStyle = '#d8c8a0'; g.fillRect(0, 0, w, h); g.fillStyle = '#7a9aa8'; g.fillRect(0, 0, w * 0.45, h); g.fillStyle = '#c8b488'; g.beginPath(); g.moveTo(w * 0.3, 0); g.lineTo(w * 0.55, h * 0.4); g.lineTo(w * 0.35, h); g.lineTo(0, h); g.lineTo(0, h * 0.6); g.closePath(); g.fill(); g.strokeStyle = '#3a2a1a'; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6); });
}

// ================= SMALL MODELS =================
// a Douglas fir: a tall dark spire of drooping tiers (vertex colours, merged)
function firGeo(h = 14, r = 2.6) { const parts = [colored(G(cyl(0.18, 0.28, h * 0.3, 5), 0, h * 0.15, 0), '#4a3424')];
  const tiers = 6; for (let i = 0; i < tiers; i++) { const k = i / tiers, rr = r * (1 - k * 0.8), hh = h * 0.24, y = h * 0.14 + k * h * 0.74;
    parts.push(colored(G(new THREE.ConeGeometry(rr, hh, 7), 0, y + hh / 2, 0, 0, i * 0.7), i % 2 ? '#2a4428' : '#34502e')); }
  return mergeGeometries(parts); }
function bushGeo() { return mergeGeometries([colored(G(new THREE.IcosahedronGeometry(0.9, 0), 0, 0.6, 0, 0, 0, 0, [1.2, 0.8, 1]), '#4a6a32'), colored(G(new THREE.IcosahedronGeometry(0.6, 0), 0.6, 0.5, 0.3), '#55763a')]); }
// a flag on a pole: a segmented plane hung from local x = 0 that ripples in the wind as a pure function of t
export function makeFlag(tex, w = 1.9, h = 1.0) {
  const geo = new THREE.PlaneGeometry(w, h, 16, 6); geo.translate(w / 2, 0, 0); const base = geo.attributes.position.array.slice();
  const m = mesh(geo, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85, side: THREE.DoubleSide }), { cast: true }); m.userData.noClip = true;
  m.userData.wave = (t, amp = 1) => { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const x = base[i * 3], y = base[i * 3 + 1], u = x / w;
      p.setXYZ(i, x - u * u * 0.06 * w, y - u * 0.05 * h + Math.sin(t * 3.1 + x * 2.4) * 0.03 * u, Math.sin(t * 5.2 - x * 3.1 + y * 0.8) * 0.12 * u * amp + Math.sin(t * 2.3 - x * 1.4) * 0.05 * u * amp); }
    p.needsUpdate = true; geo.computeVertexNormals(); };
  return m;
}
function flagPole(parent, x, y, z, tex, hgt = 9, fw = 2.6, fh = 1.4) { const g = at(new THREE.Group(), x, y, z, parent);
  at(mesh(cyl(0.07, 0.11, hgt, 8), sm('#e8e2d4', 0.6)), 0, hgt / 2, 0, g); at(mesh(new THREE.SphereGeometry(0.13, 8, 6), sm('#c9a640', 0.3, { metal: 0.7 })), 0, hgt + 0.08, 0, g);
  const f = at(makeFlag(tex, fw, fh), 0.08, hgt - fh / 2 - 0.15, 0, g); return f; }
// a split-rail ("worm") fence: rails stacked in a zigzag between points
function wormFence(parent, pts, railM, { rails = 5, h = 1.15, zig = 0.35 } = {}) { const geos = [];
  for (let i = 0; i < pts.length - 1; i++) { const a = V(pts[i][0], 0, pts[i][1]), b = V(pts[i + 1][0], 0, pts[i + 1][1]), d = b.clone().sub(a), L = d.length(); d.normalize(); const n = V(-d.z, 0, d.x);
    const seg = Math.max(1, Math.round(L / 2.6)); for (let k = 0; k < seg; k++) { const p0 = a.clone().addScaledVector(d, L * k / seg).addScaledVector(n, (k % 2 ? zig : -zig)), p1 = a.clone().addScaledVector(d, L * (k + 1) / seg).addScaledVector(n, ((k + 1) % 2 ? zig : -zig));
      const dd = p1.clone().sub(p0), l = dd.length(), yaw = Math.atan2(dd.x, dd.z);
      for (let j = 0; j < rails; j++) geos.push(G(box(0.12, 0.11, l + 0.3), (p0.x + p1.x) / 2, 0.12 + j * (h / rails) + (k % 2) * 0.05, (p0.z + p1.z) / 2, 0, yaw)); } }
  const grp = new THREE.Group(); for (const g of geos) grp.add(mesh(g, railM)); parent.add(grp); return grp; }
// muzzle-loading guns. 'field': a bronze field gun on a two-wheeled carriage with a trail (the US Army's guns).
// 'naval': a black iron 32-pounder on a four-wheeled wooden truck carriage. The barrel points down local +z.
export function makeCannon(kind = 'field') {
  const g = new THREE.Group(), wood = sm(kind === 'field' ? '#5a6a4a' : '#6a4a30', 0.8), iron = sm('#1e1c1a', 0.45, { metal: 0.6 }), bronze = sm('#9a7a3a', 0.35, { metal: 0.75 });
  const barrel = new THREE.Group(); g.add(barrel);
  if (kind === 'field') {
    for (const s of [-1, 1]) { const wh = at(mesh(new THREE.TorusGeometry(0.62, 0.05, 6, 14), wood), 0.55 * s, 0.67, 0, g); wh.rotation.y = Math.PI / 2;
      for (let i = 0; i < 6; i++) { const sp = at(mesh(box(0.04, 1.2, 0.05), wood), 0.55 * s, 0.67, 0, g); sp.rotation.x = i * Math.PI / 6; }
      at(mesh(cyl(0.1, 0.1, 0.16, 8), iron), 0.55 * s, 0.67, 0, g).rotation.z = Math.PI / 2; }
    at(mesh(cyl(0.05, 0.05, 1.3, 6), iron), 0, 0.67, 0, g).rotation.z = Math.PI / 2;
    const tr = at(mesh(box(0.22, 0.16, 2.2), wood), 0, 0.42, -1.0, g); tr.rotation.x = -0.24;
    at(barrel, 0, 0.86, 0.1, g); const b = at(mesh(cyl(0.09, 0.13, 1.6, 12), bronze), 0, 0, 0.3, barrel); b.rotation.x = Math.PI / 2; at(mesh(new THREE.SphereGeometry(0.12, 8, 6), bronze), 0, 0, -0.52, barrel);
    at(mesh(cyl(0.11, 0.11, 0.08, 12), bronze), 0, 0, 1.08, barrel).rotation.x = Math.PI / 2;
    g.userData.muzzle = V(0, 0.86, 1.25);
  } else {
    at(mesh(box(0.8, 0.32, 1.3), wood), 0, 0.36, 0, g); at(mesh(box(0.84, 0.16, 0.9), wood), 0, 0.58, -0.2, g);
    for (const s of [-1, 1]) for (const z of [-0.45, 0.45]) at(mesh(cyl(0.16, 0.16, 0.1, 10), wood), 0.43 * s, 0.17, z, g).rotation.z = Math.PI / 2;
    at(barrel, 0, 0.72, 0.05, g); const b = at(mesh(cyl(0.13, 0.2, 2.5, 12), iron), 0, 0, 0.55, barrel); b.rotation.x = Math.PI / 2; at(mesh(new THREE.SphereGeometry(0.17, 8, 6), iron), 0, 0, -0.75, barrel);
    at(mesh(cyl(0.16, 0.16, 0.1, 12), iron), 0, 0, 1.8, barrel).rotation.x = Math.PI / 2; at(mesh(cyl(0.21, 0.21, 0.12, 12), iron), 0, 0, -0.55, barrel).rotation.x = Math.PI / 2;
    g.userData.muzzle = V(0, 0.72, 1.9);
  }
  g.userData.barrel = barrel; return g;
}
// a muzzle-loading rifle-musket, its butt at the origin and the muzzle up local +y
export function makeMusket() { const g = new THREE.Group(), wood = sm('#6a4a2e', 0.6), iron = sm('#3a3a3a', 0.4, { metal: 0.6 });
  at(mesh(box(0.05, 0.38, 0.1), wood), 0, 0.19, 0, g); at(mesh(box(0.045, 0.75, 0.05), wood), 0, 0.75, 0.02, g); at(mesh(cyl(0.012, 0.012, 1.0, 6), iron), 0, 1.1, 0.035, g);
  for (const y of [0.55, 0.95]) at(mesh(box(0.05, 0.02, 0.06), iron), 0, y, 0.025, g); return g; }
// a sea-going wooden screw frigate of the 1850s, about 60 m: black hull with a white band of gun ports, three masts with
// yards and furled sails, a funnel between the fore and main masts, a bowsprit. Bow toward local +z.
export function makeShip(flagTex) {
  const g = new THREE.Group(), blk = sm('#1a1816', 0.7), white = sm('#e8e2d0', 0.8), wood = sm('#6a4e32', 0.7), sail = sm('#e2dac4', 0.9), deckM = sm('#9a8462', 0.9), copper = sm('#6a4a2e', 0.6, { metal: 0.3 });
  const L = 56, B = 13;
  const sh = new THREE.Shape(); sh.moveTo(0, L / 2 + 4); sh.quadraticCurveTo(B / 2, L / 2 - 6, B / 2, L / 6); sh.lineTo(B / 2, -L / 2 + 4); sh.quadraticCurveTo(B / 2 - 0.5, -L / 2, B / 2 - 2, -L / 2); sh.lineTo(-B / 2 + 2, -L / 2); sh.quadraticCurveTo(-B / 2 + 0.5, -L / 2, -B / 2, -L / 2 + 4); sh.lineTo(-B / 2, L / 6); sh.quadraticCurveTo(-B / 2, L / 2 - 6, 0, L / 2 + 4);
  const hull = (h, y, s, m) => { const geo = new THREE.ExtrudeGeometry(sh, { depth: h, bevelEnabled: false, curveSegments: 6 }); geo.rotateX(-Math.PI / 2); geo.rotateY(Math.PI); geo.scale(s, 1, s); return at(mesh(geo, m), 0, y, 0, g); };
  hull(3.2, -3.0, 0.94, copper); hull(2.4, 0.2, 1.0, blk); hull(1.4, 2.6, 1.0, white); hull(1.6, 4.0, 1.0, blk); hull(0.2, 5.5, 0.97, deckM);
  // gun ports along the white band
  for (const s of [-1, 1]) for (let i = 0; i < 13; i++) at(mesh(box(0.1, 0.8, 1.0), blk, { cast: false }), (B / 2 + 0.02) * s, 3.3, -L / 2 + 8 + i * 3.4, g);
  // masts, yards, furled sails, the funnel and the bowsprit
  const masts = [[L / 2 - 14, 38], [-2, 42], [-L / 2 + 10, 32]];
  for (const [z, h] of masts) { at(mesh(cyl(0.35, 0.5, h, 8), wood), 0, 5.5 + h / 2, z, g);
    for (const [y, w] of [[0.32, 22], [0.56, 17], [0.76, 12], [0.9, 8]]) { const yy = 5.5 + h * y; at(mesh(cyl(0.18, 0.18, w * (h / 42), 6), wood), 0, yy, z, g).rotation.z = Math.PI / 2; at(mesh(rbox(w * (h / 42) * 0.92, 0.7, 0.7, 0.25), sail), 0, yy - 0.35, z + 0.2, g); }
    at(mesh(rbox(3.4, 0.25, 3.0, 0.08), wood), 0, 5.5 + h * 0.36, z, g); }
  at(mesh(cyl(1.1, 1.2, 7, 12), sm('#2a2622', 0.6)), 0, 9, 9, g); at(mesh(cyl(1.15, 1.15, 0.4, 12), sm('#a8862e', 0.4, { metal: 0.6 })), 0, 11.8, 9, g);
  const bs = at(mesh(cyl(0.25, 0.4, 18, 8), wood), 0, 8, L / 2 + 10, g); bs.rotation.x = Math.PI / 2 - 0.3;
  // rigging: stays and shrouds as thin lines
  const rig = [], rp = (a, b) => { const d = b.clone().sub(a), l = d.length(); const geo = new THREE.CylinderGeometry(0.06, 0.06, l, 3); geo.translate(0, l / 2, 0); geo.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), d.normalize())); geo.translate(a.x, a.y, a.z); rig.push(geo); };
  for (const [z, h] of masts) { for (const s of [-1, 1]) for (const dz of [-2, 0, 2]) rp(V((B / 2) * s, 5.6, z + dz), V(0, 5.5 + h * 0.36, z)); for (const s of [-1, 1]) rp(V(1.6 * s, 5.5 + h * 0.36, z), V(0, 5.5 + h * 0.95, z)); }
  rp(V(0, 5.5 + 38 * 0.9, masts[0][0]), V(0, 10, L / 2 + 17)); rp(V(0, 5.5 + 42 * 0.9, masts[1][0]), V(0, 5.5 + 38 * 0.7, masts[0][0])); rp(V(0, 5.5 + 32 * 0.9, masts[2][0]), V(0, 5.5 + 42 * 0.7, masts[1][0]));
  rp(V(0, 5.5 + 32 * 0.8, masts[2][0]), V(0, 6, -L / 2));
  g.add(mesh(mergeGeometries(rig), sm('#2a2018', 0.9), { cast: false }));
  g.userData.flag = at(makeFlag(flagTex, 5.5, 2.8), 0, 5.5 + 32 + 1.4, masts[2][0] - 0.4, g); g.userData.flag.rotation.y = Math.PI / 2;   // streaming aft from the mizzen
  g.userData.funnelTop = V(0, 12.6, 9);
  return g;
}
// a ship's boat with four oars
function makeBoat() { const g = new THREE.Group(), wood = sm('#7a5a3a', 0.8), dk = sm('#4a3424', 0.8);
  const sh = new THREE.Shape(); sh.moveTo(0, 3.2); sh.quadraticCurveTo(1.0, 1.8, 0.95, 0); sh.lineTo(0.8, -2.6); sh.lineTo(-0.8, -2.6); sh.lineTo(-0.95, 0); sh.quadraticCurveTo(-1.0, 1.8, 0, 3.2);
  const geo = new THREE.ExtrudeGeometry(sh, { depth: 0.6, bevelEnabled: false }); geo.rotateX(-Math.PI / 2); at(mesh(geo, wood), 0, 0, 0, g);
  for (const z of [-1.2, 0, 1.2]) at(mesh(box(1.7, 0.06, 0.3), dk), 0, 0.45, z, g); return g; }
// a blocky sheep (Belle Vue was the company's sheep farm)
function sheepGeo() { return mergeGeometries([colored(G(rbox(0.6, 0.45, 0.9, 0.18), 0, 0.62, 0), '#e8e2d2'), colored(G(rbox(0.26, 0.28, 0.32, 0.08), 0, 0.72, 0.55), '#2a2420'),
  ...[[-0.18, 0.3], [0.18, 0.3], [-0.18, -0.3], [0.18, -0.3]].map(([x, z]) => colored(G(box(0.1, 0.42, 0.1), x, 0.21, z), '#2a2420'))]); }
// a wall tent (US Army) and a conical Sibley tent
function wallTentGeo() { const c = '#e4dcc8', d = '#cfc6b0'; const roof = new THREE.Shape([new THREE.Vector2(-1.5, 0), new THREE.Vector2(0, 1.1), new THREE.Vector2(1.5, 0)]); const rg = new THREE.ExtrudeGeometry(roof, { depth: 3.6, bevelEnabled: false }); rg.translate(0, 1.3, -1.8);
  return mergeGeometries([colored(G(box(2.9, 1.3, 3.5), 0, 0.65, 0), d), colored(rg, c), colored(G(box(0.9, 1.2, 0.05), 0, 0.62, 1.76), '#8a7e68')]); }
function sibleyGeo() { return mergeGeometries([colored(G(new THREE.ConeGeometry(2.4, 3.6, 12), 0, 1.8, 0), '#e4dcc8'), colored(G(cyl(0.12, 0.12, 0.6, 6), 0, 3.7, 0), '#8a7e68')]); }

// ================= SETS =================
export const S = {};
export const H = {};
export const WATER_Y = -0.35;
function water(g, cx, cz, size, color = '#3e5e6c') { const tex = TEX.ripple.clone(); tex.needsUpdate = true; tex.repeat.set(size / 12, size / 12);
  const m = mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshStandardMaterial({ color, map: tex, roughness: 0.32, metalness: 0.15 }), { cast: false, receive: true }); m.rotation.x = -Math.PI / 2; m.position.set(cx, WATER_Y, cz); g.add(m); m.userData.tex = tex; return m; }
const grassMat = () => new THREE.MeshStandardMaterial({ vertexColors: true, map: TEX.grass, roughness: 0.95, flatShading: true });

// ---------- SAN JUAN ISLAND, south end (1859) ----------
// Cutlar's claim at the origin: his log cabin at (-5, -3) with its door facing +z, the potato patch inside a worm fence
// (x -1.5..5.5, z 0..6). The open prairie rises south (-z) to the ridge where Pickett's company camps (z ~ -30), then
// drops to the beach and the Hudson's Bay Company wharf on Griffin Bay (shore at z ~ -46). The company's Belle Vue farm
// house stands to the north-east. Ground y = islandH(x, z).
export const CABIN = V(-5, 0, -3), PATCH = { x0: -1.5, x1: 5.5, z0: 0, z1: 6 }, CAMP = V(32, 0, -31), REDOUBT = V(-22, 0, -30), WHARF = V(12, 0, -44), FARMHOUSE = V(26, 0, 26);
export const PIG_GAP = [V(1.6, 0, 2.6), V(2.6, 0, 3.4)];   // where the pig has dug up a few plants: no potato plants here
export const islandH = (x, z) => { const fk = sstep(7, 22, Math.hypot(x - 1, z - 2)); const n = (vnoise(x / 18, z / 18) - 0.5) * 1.6 + (vnoise(x / 6 + 9, z / 6) - 0.5) * 0.3;
  return n * fk + 1.6 * sstep(-8, -24, z) * (1 - sstep(-34, -44, z)) - sstep(-36, -52, z) * 4.5 - (z > 40 ? 0 : 0) + sstep(30, 70, z) * 3; };
function buildIsland(scene) {
  const g = new THREE.Group(); scene.add(g); S.island = g; g.visible = false; H.island = islandH;
  const gc = C('#8a9a4a'), dry = C('#b8aa62'), sand = C('#c8b890'), dirt = C('#6a5038');
  g.add(terrainMesh(0, -20, 420, 360, 140, 120, islandH, (x, z, h) => { if (h < 0.15 && z < -38) return mix(sand, C('#a89870'), -h * 0.5); const v = vnoise(x / 9, z / 9); let c = mix(gc, dry, v * 0.9 + (z < -10 ? 0.3 : 0));
    if (x > PATCH.x0 - 0.6 && x < PATCH.x1 + 0.6 && z > PATCH.z0 - 0.6 && z < PATCH.z1 + 0.6) c = dirt; if (Math.hypot(x - CABIN.x, z - CABIN.z - 2) < 2.2) c = mix(c, dirt, 0.6); return c; }));
  g.children[g.children.length - 1].material = grassMat();
  water(g, 0, -260, 900);
  // the cabin: squared logs, a shake roof, a stick-and-clay chimney, a plank door and one small window
  const cab = at(new THREE.Group(), CABIN.x, islandH(CABIN.x, CABIN.z), CABIN.z, g); const logM = texMat(TEX.logs, 0.9);
  at(mesh(box(5, 2.6, 4), logM), 0, 1.3, 0, cab);
  const rs = new THREE.Shape([new THREE.Vector2(-2.9, 0), new THREE.Vector2(0, 1.7), new THREE.Vector2(2.9, 0)]); const rg = new THREE.ExtrudeGeometry(rs, { depth: 4.8, bevelEnabled: false }); rg.translate(0, 0, -2.4);
  at(mesh(rg, sm('#6a5a48', 0.95)), 0, 2.6, 0, cab); at(mesh(box(5, 1.6, 3.9), logM), 0, 3.2, 0, cab).scale.set(1, 1, 1);
  at(mesh(box(1.0, 2.0, 0.1), sm('#5a4230', 0.85)), 0.7, 1.0, 2.03, cab); at(mesh(box(0.7, 0.6, 0.08), sm('#2a2620', 0.3)), -1.4, 1.5, 2.02, cab);
  at(mesh(box(0.9, 5.2, 0.9), sm('#7a6a58', 0.95)), -2.75, 2.6, -0.8, cab);
  at(mesh(box(5.4, 0.1, 1.4), sm('#6a5a48', 0.95)), 0, 2.3, 2.6, cab).visible = false;
  at(mesh(box(1.4, 0.12, 0.8), texMat(TEX.planks, 0.9)), 0.7, 0.06, 2.45, cab);                      // doorstep
  // a woodpile and a chopping block beside the cabin
  for (let i = 0; i < 9; i++) at(mesh(cyl(0.13, 0.13, 1.0, 6), sm(i % 2 ? '#8a6a48' : '#7a5c3c', 0.9)), 2.85 + (i % 3) * 0.02, 0.15 + Math.floor(i / 3) * 0.25, -1.4 + (i % 3) * 0.27, cab).rotation.x = Math.PI / 2;
  // the potato patch: hilled rows of leafy plants (rows along x), minus the gap the pig has rooted up
  const plants = [], mounds = [], R = rng(15);
  for (let z = PATCH.z0 + 0.5; z < PATCH.z1 - 0.3; z += 0.85) for (let x = PATCH.x0 + 0.5; x < PATCH.x1 - 0.3; x += 0.62) {
    mounds.push(G(rbox(0.6, 0.16, 0.5, 0.07), x, 0.04, z));
    if (PIG_GAP.some(p => Math.hypot(x - p.x, z - p.z) < 0.95)) continue;
    const s = 0.8 + R() * 0.4, one = [colored(G(new THREE.IcosahedronGeometry(0.26 * s, 0), x, 0.3 * s, z, R(), R(), 0, [1, 0.75, 1]), R() < 0.5 ? '#4e7a34' : '#5a8a3c')];
    one.push(colored(G(new THREE.IcosahedronGeometry(0.16 * s, 0), x + (R() - 0.5) * 0.2, 0.45 * s, z + (R() - 0.5) * 0.2), '#6a9a44'));
    if (R() < 0.3) one.push(colored(G(new THREE.IcosahedronGeometry(0.05, 0), x, 0.6 * s, z), '#e8e0f0'));   // potato flowers in June
    plants.push(mergeGeometries(one));
  }
  const pl = new THREE.Group(); pl.name = 'plants'; for (const pg of plants) pl.add(mesh(pg, vcMat(0.9))); g.add(pl);
  const md = mesh(mergeGeometries(mounds), texMat(TEX.soil, 0.95), { cast: false }); g.add(md); md.userData.noClip = true;
  // the dug-up soil and a few turned-up potatoes where the pig has been rooting
  const dug = []; for (const p of PIG_GAP) for (let i = 0; i < 7; i++) dug.push(G(new THREE.IcosahedronGeometry(0.1 + R() * 0.08, 0), p.x + (R() - 0.5) * 1.2, 0.03, p.z + (R() - 0.5) * 0.9));
  const dm = mesh(mergeGeometries(dug), sm('#4a3624', 0.95), { cast: false }); g.add(dm); dm.userData.noClip = true;
  const tat = []; for (let i = 0; i < 6; i++) tat.push(G(new THREE.IcosahedronGeometry(0.06, 0), 2.1 + (R() - 0.5) * 1.6, 0.05, 3.0 + (R() - 0.5) * 1.2, 0, 0, 0, [1.3, 1, 1]));
  const tm = mesh(mergeGeometries(tat), sm('#b8946a', 0.8), { cast: false }); g.add(tm); tm.userData.noClip = true;
  wormFence(g, [[PATCH.x0 - 0.8, PATCH.z0 - 0.8], [PATCH.x1 + 0.8, PATCH.z0 - 0.8], [PATCH.x1 + 0.8, PATCH.z1 + 0.8], [PATCH.x0 - 0.8, PATCH.z1 + 0.8], [PATCH.x0 - 0.8, 3.4]], sm('#8a7458', 0.9));
  // Douglas firs: a forest edge behind the claim and along the north, scattered trees on the prairie
  const fir = firGeo(), FR = rng(33);
  scatter(g, fir, vcMat(0.9), 260, (i, o) => { const a = FR() * Math.PI * 2, d = 26 + FR() * 120; const x = Math.cos(a) * d - 10, z = Math.sin(a) * d + 30; if (z < 8 || (Math.abs(x - FARMHOUSE.x) < 10 && Math.abs(z - FARMHOUSE.z) < 10) || Math.hypot(x - 6, z - 12) < 15 || (x > -14 && x < 14 && z < 18)) return false; o.position.set(x, islandH(x, z) - 0.2, z); o.scale.setScalar(0.8 + FR() * 0.7); o.rotation.y = FR() * 6; });
  scatter(g, fir, vcMat(0.9), 12, (i, o) => { const x = -95 + FR() * 50, z = -26 + FR() * 30; o.position.set(x, islandH(x, z) - 0.2, z); o.scale.setScalar(0.7 + FR() * 0.6); o.rotation.y = FR() * 6; });
  scatter(g, fir, vcMat(0.9), 3, (i, o) => { const p = [[-12, 6], [-14.5, 9], [-9.8, 11]][i]; o.position.set(p[0], islandH(p[0], p[1]) - 0.2, p[1]); o.scale.setScalar([1.1, 0.9, 1.0][i]); });
  scatter(g, bushGeo(), vcMat(0.9), 60, (i, o) => { const x = -50 + FR() * 100, z = -30 + FR() * 70; if ((x > -10 && x < 12 && z > -10 && z < 14) || z < -14) return false; o.position.set(x, islandH(x, z) - 0.1, z); o.scale.setScalar(0.6 + FR() * 0.8); });
  // the Hudson's Bay Company farm: a whitewashed farmhouse with the company flag, a barn, sheep on the prairie
  const fh = at(new THREE.Group(), FARMHOUSE.x, islandH(FARMHOUSE.x, FARMHOUSE.z), FARMHOUSE.z, g); fh.rotation.y = -2.3; const clapM = texMat(TEX.clap, 0.9);
  at(mesh(box(9, 3.4, 6), clapM), 0, 1.7, 0, fh); const r2 = new THREE.Shape([new THREE.Vector2(-5, 0), new THREE.Vector2(0, 2.4), new THREE.Vector2(5, 0)]); const rg2 = new THREE.ExtrudeGeometry(r2, { depth: 6.8, bevelEnabled: false }); rg2.translate(0, 0, -3.4);
  at(mesh(rg2, sm('#5a4a3c', 0.9)), 0, 3.4, 0, fh); for (const x of [-3, -1, 3]) at(mesh(box(0.8, 1.1, 0.06), sm('#2a2a2a', 0.3)), x, 2.0, 3.02, fh); at(mesh(box(1.0, 2.1, 0.06), sm('#4a3a2a', 0.8)), 1, 1.05, 3.02, fh);
  const barn = at(new THREE.Group(), -9, 0, -4, fh); at(mesh(box(8, 4, 6), texMat(TEX.logs, 0.9)), 0, 2, 0, barn); at(mesh(rg2, sm('#5a4a3c', 0.9)), 0, 4, 0, barn).scale.set(0.85, 0.9, 0.9);
  const hbcFlag = flagPole(fh, 6.5, 0, 4, TEX.hbc, 10, 2.8, 1.4);
  const hbcSign = at(new THREE.Group(), 6.9, 0, 11.7, g); hbcSign.rotation.y = -2.45;
  for (const s of [-1, 1]) at(mesh(box(0.14, 2.2, 0.14), sm('#5a4430', 0.9)), 1.3 * s, 1.1, 0, hbcSign);
  at(mesh(new THREE.PlaneGeometry(2.9, 0.75), texMat(TEX.hbcSign, 0.8), { cast: false }), 0, 1.75, 0.08, hbcSign); at(mesh(box(3.0, 0.82, 0.06), sm('#5a4430', 0.9)), 0, 1.75, 0.03, hbcSign);
  hbcSign.position.y = islandH(hbcSign.position.x, hbcSign.position.z);
  const SR = rng(8); scatter(g, sheepGeo(), vcMat(0.9), 22, (i, o) => { const x = 14 + SR() * 30, z = 8 + SR() * 22; if (Math.hypot(x - FARMHOUSE.x, z - FARMHOUSE.z) < 9) return false; o.position.set(x, islandH(x, z), z); o.rotation.y = SR() * 6; });
  // Pickett's camp on the ridge: wall tents in rows, a Sibley tent, the flagstaff, stacked arms
  const camp = at(new THREE.Group(), CAMP.x, 0, CAMP.z, g); const tentM = vcMat(0.95);
  scatter(camp, wallTentGeo(), tentM, 12, (i, o) => { const x = (i % 6) * 4.2 - 10.5, z = Math.floor(i / 6) * 6 - 3; o.position.set(x, islandH(CAMP.x + x, CAMP.z + z), z); });
  scatter(camp, sibleyGeo(), tentM, 2, (i, o) => { const x = 14 + i * 6, z = -1; o.position.set(x, islandH(CAMP.x + x, CAMP.z + z), z); });
  const usFlag = flagPole(camp, 0, islandH(CAMP.x, CAMP.z + 6), 6, TEX.us, 11, 3.2, 1.7);
  // the redoubt: a ring of heaped earth with gun embrasures, parapet 1.5 m (dug by the company in August 1859)
  const red = at(new THREE.Group(), REDOUBT.x, islandH(REDOUBT.x, REDOUBT.z), REDOUBT.z, g); const earth = sm('#7a6446', 0.95);
  // the parapet in four arcs: embrasures where the three guns look south over Griffin Bay, and the gateway on the north side
  for (const [a0, a1] of [[-130.6, -97], [-83, -49.4], [-35.4, 76], [104, 219.4]]) { const nS = Math.ceil((a1 - a0) / 10); for (let k = 0; k < nS; k++) { const b0 = a0 + (a1 - a0) * k / nS, sa = (a1 - a0) / nS * Math.PI / 180; const sg = new THREE.TorusGeometry(9, 1.7, 5, 2, sa);
      sg.rotateZ(b0 * Math.PI / 180); sg.rotateX(Math.PI / 2); sg.scale(1, 0.85, 1); at(mesh(sg, earth), 0, -0.1, 0, red); } }
  const spoil = at(mesh(new THREE.CylinderGeometry(0.35, 1.0, 0.7, 6), earth), -4.5, 0.25, 1.5, red);
  // the beach and the Hudson's Bay Company wharf; ships' boats drawn up on the shingle
  { let zs = -28; while (islandH(WHARF.x, zs) > 0.5 && zs > -60) zs -= 0.1; WHARF.z = zs + 1.6; }
  const wh = at(new THREE.Group(), WHARF.x, 0, WHARF.z, g); const pl2 = texMat(TEX.planks, 0.9); pl2.map = TEX.planks.clone(); pl2.map.needsUpdate = true; pl2.map.repeat.set(1, 6);
  at(mesh(box(3.2, 0.2, 22), pl2), 0, 0.5, -9, wh); for (let z = 0; z > -20; z -= 2.5) for (const s of [-1, 1]) at(mesh(cyl(0.15, 0.15, 4, 6), sm('#4a3a2a', 0.9)), 1.5 * s, -1.3, z, wh);
  const boats = []; for (const [x, z, ry] of [[-6, -48.5, 0.3], [-9, -48, -0.2], [5, -49, 0.1]]) { const b = makeBoat(); b.position.set(x, islandH(x, z) + 0.05, z); b.rotation.set(0, ry, 0.08); g.add(b); boats.push(b); }
  g.userData = { flags: [hbcFlag, usFlag], water: g.children[1], camp, redoubt: red, boats, plants: pl };
}

// ---------- THE SHIPS: Captain Hornby's frigates in Griffin Bay, seen from the shore ----------
export const SHIPS = [];
function buildShips(scene) { for (let i = 0; i < 3; i++) { const s = makeShip(TEX.union); s.visible = false; scene.add(s); SHIPS.push(s); } }

// ---------- THE GUN DECK: on the upper deck of a British frigate in the bay ----------
// The deck runs along z; the starboard bulwark at x = 3.6 with the guns run out through the ports toward +x (the island).
export const DECKY = 0;
function buildDeck(scene) {
  const g = new THREE.Group(); scene.add(g); S.deck = g; g.visible = false; H.deck = () => 0;
  const pm = texMat(TEX.planks.clone(), 0.85); pm.map.needsUpdate = true; pm.map.repeat.set(3, 10);
  at(mesh(box(8, 0.3, 40), pm, { cast: false }), 0, -0.15, 0, g);
  const blk = sm('#1c1a18', 0.7), wht = sm('#e2dccb', 0.8), wood = sm('#6a4e32', 0.75);
  for (const s of [-1, 1]) { for (let z = -19; z < 19; z += 4) { at(mesh(box(0.3, 1.2, 2.8), blk), 3.75 * s, 0.6, z + 2, g); }
    at(mesh(box(0.4, 0.14, 40), wood), 3.75 * s, 1.27, 0, g); at(mesh(box(0.3, 0.3, 40), blk), 3.75 * s, -0.15, 0, g);
    for (let z = -19; z <= 19; z += 4) at(mesh(box(0.3, 0.12, 1.2), blk), 3.75 * s, 1.14, z, g); }
  const guns = []; for (const z of [-16, -12, -8, -4, 0, 4, 8, 12]) { const c = makeCannon('naval'); c.position.set(2.2, 0, z); c.rotation.y = Math.PI / 2; g.add(c); guns.push(c); }
  // the mainmast, its fife rail with belaying pins, coiled rope; shrouds up to the top
  at(mesh(cyl(0.45, 0.5, 30, 10), wood), -1.2, 15, 2, g); at(mesh(box(2.4, 0.18, 2.4), wood), -1.2, 1.0, 2, g); for (const [x, z] of [[-2.3, 0.9], [-0.1, 0.9], [-2.3, 3.1], [-0.1, 3.1]]) at(mesh(box(0.14, 1.0, 0.14), wood), x, 0.5, z, g);
  for (let i = 0; i < 3; i++) at(mesh(new THREE.TorusGeometry(0.32 - i * 0.07, 0.05, 4, 10), sm('#8a7452', 0.95)), -2.6, 0.05 + i * 0.07, 6 + i * 0.02, g).rotation.x = Math.PI / 2;
  const rig = []; const rp = (a, b) => { const d = b.clone().sub(a), l = d.length(); const geo = new THREE.CylinderGeometry(0.03, 0.03, l, 3); geo.translate(0, l / 2, 0); geo.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), d.normalize())); geo.translate(a.x, a.y, a.z); rig.push(geo); };
  for (const s of [-1, 1]) for (const dz of [-1.6, -0.6, 0.4, 1.4, 2.4]) rp(V(3.9 * s, 1.3, 2 + dz), V(-1.2, 16, 2));
  { const rm = mesh(mergeGeometries(rig), sm('#2a2018', 0.9), { cast: false }); rm.userData.noClip = true; g.add(rm); }
  // a capstan and a ship's bell on a frame
  at(mesh(cyl(0.5, 0.6, 1.0, 10), wood), -1.8, 0.5, -9, g); const bellF = at(new THREE.Group(), -2.6, 0, 14, g); for (const s of [-1, 1]) at(mesh(box(0.12, 2.0, 0.12), wood), 0.4 * s, 1.0, 0, bellF); at(mesh(box(0.95, 0.12, 0.14), wood), 0, 2.0, 0, bellF);
  at(mesh(cyl(0.12, 0.2, 0.3, 10), sm('#b8963c', 0.3, { metal: 0.8 })), 0, 1.78, 0, bellF);
  // sea around, and the island's shore across the water (prairie rising to dark firs)
  water(g, 0, 0, 900, '#3a5866');
  const shoreM = sm('#6a7a44', 0.95); shoreM.side = THREE.DoubleSide; const shore = mesh(new THREE.CylinderGeometry(360, 380, 6, 40, 1, true, 0.5, 2.1), shoreM, { cast: false }); shore.position.set(0, 0.5, 0); g.add(shore);
  const FR = rng(9); scatter(g, firGeo(), vcMat(0.9), 160, (i, o) => { const a = 0.5 + FR() * 2.1, rr = 372 + FR() * 25; const x = Math.sin(a) * rr, z = Math.cos(a) * rr; o.position.set(x, 2.5, z); o.scale.setScalar(2 + FR() * 1.5); });
  const ship2 = makeShip(TEX.union); ship2.position.set(95, -0.35, -70); ship2.rotation.y = 0.15; g.add(ship2);
  g.userData = { guns, water: g.children.find(o => o.userData.tex), ship2, flag: at(makeFlag(TEX.union, 3.2, 1.6), -1.0, 22, 2, g) };
}
const lerpN = (a, b, k) => a + (b - a) * k;

// ---------- ENGLISH CAMP, Garrison Bay (1860-1872) ----------
// The Royal Marines' blockhouse on the shore (two storeys, whitewashed), a barracks, the flagstaff with the Union Flag,
// a parade ground in front. The shore runs along x at z = -12, Garrison Bay beyond.
export const BLOCK = V(-4, 0, -8);
const garrH = (x, z) => -sstep(-11, -18, z) * 2.4 + sstep(6, 30, z) * (2 + vnoise(x / 10, z / 10) * 3) + (vnoise(x / 7, z / 7) - 0.5) * 0.2 * sstep(4, 10, Math.abs(x) + Math.abs(z));
function buildGarrison(scene) {
  const g = new THREE.Group(); scene.add(g); S.garrison = g; g.visible = false; H.garrison = garrH;
  g.add(terrainMesh(0, 20, 300, 260, 100, 90, garrH, (x, z, h) => h < 0 ? C('#9a8a66') : mix(C('#7a9a48'), C('#5a7a3a'), vnoise(x / 8, z / 8)))); g.children[0].material = grassMat();
  water(g, 0, -200, 600, '#3a5a62');
  const clapM = texMat(TEX.clap, 0.9), roofM = sm('#5a4a3c', 0.9), dk = sm('#3a3430', 0.7);
  const bh = at(new THREE.Group(), BLOCK.x, 0, BLOCK.z, g); at(mesh(box(5, 3, 5), clapM), 0, 1.5, 0, bh); const up = at(mesh(box(6, 2.8, 6), clapM), 0, 4.4, 0, bh); up.rotation.y = Math.PI / 4;
  at(mesh(new THREE.ConeGeometry(4.9, 2.6, 4), roofM), 0, 7.1, 0, bh); for (const s of [-1, 1]) at(mesh(box(0.5, 0.25, 0.06), dk), s * 1.2, 1.8, 2.52, bh); at(mesh(box(1.0, 2.0, 0.06), dk), 0, 1.0, 2.52, bh);
  const bar = at(new THREE.Group(), 11, 0, 5, g); at(mesh(box(14, 3.2, 5.5), clapM), 0, 1.6, 0, bar); const rs = new THREE.Shape([new THREE.Vector2(-3.2, 0), new THREE.Vector2(0, 1.8), new THREE.Vector2(3.2, 0)]); const rg = new THREE.ExtrudeGeometry(rs, { depth: 14.4, bevelEnabled: false }); rg.rotateY(Math.PI / 2); rg.translate(-7.2, 0, 0);
  at(mesh(rg, roofM), 0, 3.2, 0, bar); for (let i = 0; i < 6; i++) at(mesh(box(0.8, 1.2, 0.06), sm('#2a2a2a', 0.3)), -5.5 + i * 2.2, 1.9, -2.77, bar);
  const flag = flagPole(g, 2.5, 0, -4.5, TEX.union, 12, 3.0, 1.5);
  const hedge = []; for (let i = 0; i < 8; i++) hedge.push(G(rbox(1.6, 0.7, 0.7, 0.2), -14 + i * 1.7, 0.35, 6)); g.add(mesh(mergeGeometries(hedge), sm('#3a5a2a', 0.9)));
  const FR = rng(12); scatter(g, firGeo(), vcMat(0.9), 200, (i, o) => { const x = -120 + FR() * 240, z = 10 + FR() * 110; if (Math.abs(x - 2) < 26 && z < 22) return false; o.position.set(x, garrH(x, z) - 0.2, z); o.scale.setScalar(0.8 + FR() * 0.7); o.rotation.y = FR() * 6; });
  scatter(g, firGeo(), vcMat(0.9), 60, (i, o) => { const x = -150 + FR() * 300, z = -110 - FR() * 40; o.position.set(x, 1.5, z); o.scale.setScalar(1 + FR() * 0.8); });
  g.userData = { flag, water: g.children[1] };
}

// ---------- BERLIN, October 1872: the Kaiser's study ----------
// A panelled room: the desk along x at z = 0 (the Kaiser sits on its -z side, facing +z), a tall window on the +x wall.
export const DESK = V(0, 0, 0);
function buildStudy(scene) {
  const g = new THREE.Group(); scene.add(g); S.study = g; g.visible = false; H.study = () => 0;
  const pan = texMat(TEX.panel, 0.8), fl = texMat(TEX.planks.clone(), 0.7, { color: C('#8a6a4a') }); fl.map.needsUpdate = true; fl.map.repeat.set(4, 4);
  at(mesh(box(12, 0.2, 12), fl, { cast: false }), 0, -0.1, 0, g);
  at(mesh(box(12, 5, 0.2), pan), 0, 2.5, -4.5, g); at(mesh(box(0.2, 5, 12), pan), -5, 2.5, 0, g);
  const wx = at(new THREE.Group(), 5, 0, 0, g); at(mesh(box(0.2, 5, 3.2), pan), 0, 2.5, -4.4, wx); at(mesh(box(0.2, 5, 3.2), pan), 0, 2.5, 4.4, wx); at(mesh(box(0.2, 0.9, 5.6), pan), 0, 0.45, 0, wx); at(mesh(box(0.2, 0.7, 5.6), pan), 0, 4.65, 0, wx);
  at(mesh(box(0.05, 3.4, 5.6), mat('#e8eef4', { emissive: '#dfe8f0', ei: 1.4, flat: false }), { cast: false }), 0.08, 2.6, 0, wx);
  for (const z of [-1.4, 0, 1.4]) at(mesh(box(0.08, 3.4, 0.08), sm('#3a2618', 0.7)), -0.02, 2.6, z, wx); at(mesh(box(0.08, 0.08, 5.6), sm('#3a2618', 0.7)), -0.02, 2.6, 0, wx);
  for (const s of [-1, 1]) at(mesh(box(0.15, 4.2, 1.1), sm('#6a1e1e', 0.95)), -0.2, 2.6, 2.6 * s, wx);
  const desk = at(new THREE.Group(), DESK.x, 0, DESK.z, g), dw = sm('#4a2a18', 0.55);
  at(mesh(box(2.2, 0.08, 1.1), dw), 0, 0.88, 0, desk); at(mesh(box(2.16, 0.02, 1.06), sm('#2e4a2e', 0.9)), 0, 0.93, 0, desk);
  for (const s of [-1, 1]) at(mesh(box(0.6, 0.84, 1.0), dw), 0.78 * s, 0.42, 0, desk);
  at(mesh(box(0.98, 0.6, 0.05), dw), 0, 0.5, 0.5, desk);
  const doc = at(mesh(new THREE.PlaneGeometry(0.42, 0.56), texMat(TEX.award, 0.9), { cast: false }), 0.05, 0.945, -0.22, desk); doc.rotation.x = -Math.PI / 2; doc.rotation.z = 0.08;
  const ink = at(mesh(cyl(0.05, 0.06, 0.08, 10), sm('#1a1a22', 0.2)), -0.55, 0.98, 0.05, desk);
  const quill = at(new THREE.Group(), -0.53, 1.04, 0.03, desk); const qv = at(mesh(new THREE.ConeGeometry(0.03, 0.34, 4), sm('#f2efe6', 0.8)), 0, 0.17, 0, quill); qv.scale.z = 0.25; quill.rotation.set(0.3, 0, 0.35);
  const wax = at(mesh(cyl(0.035, 0.035, 0.12, 8), sm('#a01e1e', 0.4)), 0.8, 1.0, -0.15, desk);
  const sealMark = at(mesh(cyl(0.05, 0.05, 0.01, 12), sm('#9a1a1a', 0.35)), 0.2, 0.95, -0.05, desk); sealMark.visible = false;
  for (const x of [-0.95, 0.95]) { const cs = at(new THREE.Group(), x, 0.92, -0.4, desk); at(mesh(cyl(0.06, 0.08, 0.04, 8), sm('#b8963c', 0.3, { metal: 0.8 })), 0, 0.02, 0, cs); at(mesh(cyl(0.02, 0.025, 0.3, 6), sm('#b8963c', 0.3, { metal: 0.8 })), 0, 0.18, 0, cs); at(mesh(cyl(0.022, 0.022, 0.16, 6), sm('#f2ecd8', 0.6)), 0, 0.41, 0, cs); }
  const chair = at(new THREE.Group(), 0, 0, -0.95, g), cm = sm('#3a2014', 0.6), cu = sm('#7a1e1e', 0.9);
  at(mesh(box(0.6, 0.08, 0.4), cm), 0, 0.46, -0.08, chair); at(mesh(box(0.56, 0.06, 0.36), cu), 0, 0.52, -0.08, chair); for (const sx of [-1, 1]) for (const sz of [-1, 1]) at(mesh(box(0.06, 0.46, 0.06), cm), 0.26 * sx, 0.23, -0.08 + 0.16 * sz, chair);
  at(mesh(box(0.62, 0.24, 0.34), sm('#5a1a1a', 0.9)), 0, 0.12, 0.38, chair);   // a footstool
  at(mesh(box(0.62, 0.9, 0.08), cm), 0, 0.98, -0.3, chair); at(mesh(box(0.52, 0.7, 0.04), cu), 0, 0.98, -0.25, chair);
  const map = at(mesh(new THREE.PlaneGeometry(2.2, 1.7), texMat(TEX.mapWall, 0.8), { cast: false }), -1.4, 2.6, -4.38, g);
  const frame = at(mesh(box(1.3, 1.6, 0.06), sm('#a8862e', 0.35, { metal: 0.6 })), 2.2, 2.7, -4.36, g); at(mesh(box(1.1, 1.4, 0.02), sm('#3a3026', 0.8)), 2.2, 2.7, -4.32, g);
  const globe = at(new THREE.Group(), -3.6, 0, -3, g); at(mesh(cyl(0.05, 0.25, 0.9, 8), dw), 0, 0.45, 0, globe); at(mesh(new THREE.SphereGeometry(0.35, 14, 10), sm('#c8b488', 0.6)), 0, 1.25, 0, globe);
  g.userData = { doc, quill, sealMark, wax, chair };
}

// ---------- THE MAP: the Salish Sea, Vancouver Island to Washington Territory ----------
const ML0 = -123.05, MLA0 = 48.55, MK = 100;
export const MLL = (lon, lat) => V((lon - ML0) * MK * Math.cos(48.6 * Math.PI / 180), 0, -(lat - MLA0) * MK);
const VANISLE = [[-124.6, 49.6], [-124.2, 49.4], [-123.94, 49.17], [-123.82, 48.99], [-123.71, 48.92], [-123.64, 48.86], [-123.6, 48.74], [-123.55, 48.65], [-123.5, 48.57], [-123.46, 48.62], [-123.41, 48.7], [-123.39, 48.65], [-123.37, 48.56], [-123.36, 48.52], [-123.29, 48.46], [-123.3, 48.42], [-123.37, 48.41], [-123.43, 48.43], [-123.55, 48.37], [-123.72, 48.36], [-124.1, 48.43], [-124.7, 48.6], [-124.7, 49.6]];
const OLYMPIC = [[-124.7, 48.2], [-123.6, 48.14], [-123.43, 48.12], [-123.1, 48.16], [-122.95, 48.06], [-122.8, 48.1], [-122.75, 48.12], [-122.68, 47.9], [-122.6, 47.5], [-124.7, 47.5]];
const MAINLAND = [[-123.3, 49.6], [-123.22, 49.25], [-123.15, 49.1], [-123.08, 48.98], [-123.0, 49.0], [-122.85, 49.0], [-122.76, 48.97], [-122.73, 48.9], [-122.6, 48.78], [-122.5, 48.75], [-122.55, 48.62], [-122.5, 48.55], [-122.55, 48.46], [-122.4, 48.3], [-122.35, 47.9], [-122.3, 47.5], [-121.5, 47.5], [-121.5, 49.6]];
const WHIDBEY = [[-122.66, 48.41], [-122.72, 48.3], [-122.68, 48.17], [-122.6, 48.03], [-122.45, 47.9], [-122.35, 47.95], [-122.47, 48.1], [-122.53, 48.25], [-122.6, 48.38]];
const FIDALGO = [[-122.7, 48.52], [-122.6, 48.52], [-122.56, 48.44], [-122.65, 48.41], [-122.7, 48.45]];
const SANJUAN = [[-123.15, 48.62], [-123.18, 48.58], [-123.15, 48.52], [-123.08, 48.47], [-122.96, 48.45], [-123.0, 48.48], [-122.98, 48.51], [-123.01, 48.54], [-123.06, 48.59], [-123.1, 48.62]];
const ORCAS = [[-123.05, 48.66], [-122.95, 48.72], [-122.85, 48.71], [-122.8, 48.66], [-122.75, 48.66], [-122.8, 48.6], [-122.88, 48.64], [-122.92, 48.6], [-123.0, 48.61]];
const LOPEZ = [[-122.93, 48.56], [-122.85, 48.57], [-122.81, 48.45], [-122.88, 48.42], [-122.93, 48.48]];
const SHAW = [[-122.99, 48.59], [-122.92, 48.59], [-122.93, 48.555], [-122.99, 48.565]];
const GULF = [[[-123.58, 48.9], [-123.4, 48.88], [-123.38, 48.76], [-123.5, 48.72], [-123.6, 48.8]], [[-123.3, 48.81], [-123.2, 48.77], [-123.25, 48.73], [-123.33, 48.76]], [[-123.62, 49.0], [-123.32, 48.89], [-123.3, 48.86], [-123.58, 48.97]]];
export const HARO = [[-123.25, 48.22], [-123.22, 48.4], [-123.2, 48.52], [-123.24, 48.62], [-123.2, 48.72], [-123.1, 48.78], [-122.98, 48.83], [-122.85, 48.93], [-122.78, 49.0]];
export const ROSARIO = [[-123.25, 48.22], [-122.95, 48.3], [-122.77, 48.42], [-122.74, 48.55], [-122.74, 48.68], [-122.8, 48.82], [-122.85, 48.93], [-122.78, 49.0]];
export const MAPPINS = { victoria: MLL(-123.37, 48.43), sanjuan: MLL(-123.07, 48.54), wash: MLL(-122.45, 48.62), vanisle: MLL(-123.85, 48.75), haro: MLL(-123.21, 48.48), rosario: MLL(-122.76, 48.5), americanCamp: MLL(-123.02, 48.47), englishCamp: MLL(-123.15, 48.59), parallel: MLL(-123.3, 49.0) };
function buildMap(scene) {
  const g = new THREE.Group(); scene.add(g); S.map = g; g.visible = false; H.map = () => 0;
  const LO0 = -124.3, LO1 = -121.8, LA0 = 47.75, LA1 = 49.35, W = 2048, Hh = Math.round(2048 * (LA1 - LA0) / ((LO1 - LO0) * Math.cos(48.6 * Math.PI / 180)));
  const X = lon => (lon - LO0) / (LO1 - LO0) * W, Y = lat => (1 - (lat - LA0) / (LA1 - LA0)) * Hh;
  const poly = (c, pts) => { c.beginPath(); pts.forEach(([lo, la], i) => i ? c.lineTo(X(lo), Y(la)) : c.moveTo(X(lo), Y(la))); c.closePath(); };
  const tex = canvasTex(W, Hh, (c, w, h) => { const r = rng(5);
    c.fillStyle = '#5a7480'; c.fillRect(0, 0, w, h); c.strokeStyle = 'rgba(220,230,235,0.07)'; c.lineWidth = 2; for (let y = 0; y < h; y += 14) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); }
    const lands = [VANISLE, OLYMPIC, MAINLAND, WHIDBEY, FIDALGO, SANJUAN, ORCAS, LOPEZ, SHAW, ...GULF];
    for (const pts of lands) { poly(c, pts); c.fillStyle = '#d9c9a4'; c.fill(); c.strokeStyle = '#6a5440'; c.lineWidth = 4; c.stroke(); }
    for (const pts of lands) { c.save(); poly(c, pts); c.clip(); for (let i = 0; i < 2500; i++) { c.fillStyle = r() < 0.5 ? 'rgba(120,90,60,0.07)' : 'rgba(255,250,235,0.07)'; c.fillRect(r() * w, r() * h, 4 + r() * 10, 3 + r() * 8); } c.restore(); }
    c.save(); poly(c, VANISLE); c.fillStyle = 'rgba(190,60,50,0.13)'; c.fill(); for (const p of GULF) { poly(c, p); c.fill(); } c.restore();
    c.save(); for (const p of [OLYMPIC, MAINLAND, WHIDBEY, FIDALGO]) { poly(c, p); c.fillStyle = 'rgba(60,80,150,0.12)'; c.fill(); } c.restore();
    c.strokeStyle = 'rgba(60,40,30,0.5)'; c.lineWidth = 3; c.setLineDash([14, 10]); c.beginPath(); c.moveTo(X(-122.76), Y(49.0)); c.lineTo(w, Y(49.0)); c.stroke(); c.setLineDash([]);
    c.strokeStyle = 'rgba(60,40,30,0.16)'; c.lineWidth = 1.5; c.setLineDash([8, 8]); for (let lo = -124; lo <= -122; lo += 0.5) { c.beginPath(); c.moveTo(X(lo), 0); c.lineTo(X(lo), h); c.stroke(); } for (let la = 48; la <= 49.2; la += 0.5) { c.beginPath(); c.moveTo(0, Y(la)); c.lineTo(w, Y(la)); c.stroke(); } c.setLineDash([]);
    c.textAlign = 'center'; c.font = 'italic 600 30px "Playfair Display"'; c.fillStyle = 'rgba(230,240,245,0.6)'; c.fillText('Strait of Juan de Fuca', X(-123.55), Y(48.27)); c.fillText('Strait of Georgia', X(-123.3), Y(49.1));
    c.font = '600 26px Rubik'; c.fillStyle = 'rgba(80,60,40,0.5)'; c.fillText('49th parallel', X(-122.25), Y(49.0) - 12); });
  const pw = (LO1 - LO0) * MK * Math.cos(48.6 * Math.PI / 180), ph = (LA1 - LA0) * MK;
  const plane = mesh(new THREE.PlaneGeometry(pw, ph), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.95 }), { cast: false, receive: true }); plane.rotation.x = -Math.PI / 2; plane.position.copy(MLL((LO0 + LO1) / 2, (LA0 + LA1) / 2)); g.add(plane);
  // the Olympic and Cascade mountains as low peaks, firs on the islands
  const R = rng(91), mt = [];
  const peaks = (lo0, lo1, la0, la1, n, hmax) => { for (let i = 0; i < n; i++) { const p = MLL(lo0 + R() * (lo1 - lo0), la0 + R() * (la1 - la0)), hh = hmax * (0.4 + R() * 0.6); mt.push(colored(G(new THREE.ConeGeometry(hh * 0.9, hh, 5), p.x, hh / 2, p.z, 0, R() * 3), '#b8a88a')); mt.push(colored(G(new THREE.ConeGeometry(hh * 0.34, hh * 0.36, 5), p.x, hh * 0.82, p.z, 0, R() * 3), '#efece4')); } };
  peaks(-124.2, -123.3, 47.78, 47.98, 30, 6); peaks(-122.1, -121.85, 48.0, 49.2, 26, 6); peaks(-124.2, -123.9, 48.75, 49.3, 14, 4);
  g.add(mesh(mergeGeometries(mt), vcMat(), { cast: true }));
  const toV = ll => ll.map(([lo, la]) => MLL(lo, la).setY(0.25));
  const line = (pts, col, r) => { const cv = new THREE.CatmullRomCurve3(toV(pts), false, 'catmullrom', 0.3); const m = mesh(new THREE.TubeGeometry(cv, 300, r, 6, false), mat(col, { emissive: col, ei: 0.35, flat: false }), { cast: false }); m.userData.noAO = true; g.add(m); return m; };
  const haro = line(HARO, '#3a5ab0', 0.55), rosario = line(ROSARIO, '#d8402e', 0.55);
  const dot = (p, col = '#f6eedf') => { const d = mesh(cyl(0.9, 0.9, 0.35, 16), mat(col, { flat: false }), { cast: false }); d.position.copy(p).setY(0.3); g.add(d); return d; };
  const dots = { victoria: dot(MAPPINS.victoria), americanCamp: dot(MAPPINS.americanCamp, '#e0483a'), englishCamp: dot(MAPPINS.englishCamp, '#e0483a') };
  // the island itself, lifted: tinted red (disputed) or blue (American) by the scene
  const isl = new THREE.Shape(SANJUAN.map(([lo, la]) => { const p = MLL(lo, la); return new THREE.Vector2(p.x, -p.z); }));
  const ig = new THREE.ExtrudeGeometry(isl, { depth: 0.6, bevelEnabled: false }); ig.rotateX(-Math.PI / 2); const islM = mat('#d9c9a4', { flat: false, emissive: '#000000', ei: 1 });
  const island = mesh(ig, islM, { cast: true }); island.position.y = 0.02; g.add(island);
  g.userData = { haro, rosario, haroIdx: haro.geometry.index.count, rosIdx: rosario.geometry.index.count, dots, island, islM };
}

export function buildSets(scene) { makeTextures(); buildIsland(scene); buildShips(scene); buildDeck(scene); buildGarrison(scene); buildStudy(scene); buildMap(scene); }

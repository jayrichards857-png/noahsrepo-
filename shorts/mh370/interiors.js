// Interior sets: KLIA terminal (with the memorial wall), Beijing arrivals hall, air traffic control room,
// press briefing room, the map table, and the 777 cabin.
import { THREE, mat, mesh, rbox, box, cyl, at, V, rng, clamp, lerp, mergeGeometries, shade } from './engine.js';
import { glowSprite } from './plane.js';
import { loadLand, PLACES } from './geo.js';
import { feature } from './node_modules/topojson-client/src/index.js';

const sm = (c, rough = 0.7, extra = {}) => mat(c, { rough, flat: false, ...extra });
const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.userData = { c, g }; return t; };
const screenMat = (tex, ei = 1) => new THREE.MeshBasicMaterial({ map: tex, color: new THREE.Color(ei, ei, ei) }); // screens are self-lit (no highlights)

// ---------- flight information display ----------
function boardTex(rows, { title = 'DEPARTURES', w = 1024, h = 640 } = {}) {
  const t = canvasTex(w, h, () => {});
  t.userData.draw = (flash = 1) => {
    const g = t.userData.g; g.fillStyle = '#05070b'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#0f1a2c'; g.fillRect(0, 0, w, 88); g.fillStyle = '#f2f2f2'; g.font = '700 46px Arial'; g.fillText(title, 28, 60);
    g.font = '600 28px Arial'; g.fillStyle = '#8aa0b8'; ['TIME', 'FLIGHT', 'TO', 'REMARKS'].forEach((s, i) => g.fillText(s, [28, 170, 360, 720][i], 128));
    rows.forEach((r, i) => {
      const y = 190 + i * 74;
      g.save(); if (!r.hi) g.filter = 'blur(3px)';
      g.fillStyle = i % 2 ? '#0a0f16' : '#070b10'; g.fillRect(0, y - 48, w, 70);
      g.font = '700 40px Arial'; g.fillStyle = '#ffcc3d'; g.fillText(r.time, 28, y); g.fillText(r.flight, 170, y); g.fillText(r.to, 360, y);
      g.fillStyle = r.hi ? (r.remarkColor || '#ffcc3d') : '#ffcc3d'; g.globalAlpha = r.hi && r.blink ? flash : 1; g.fillText(r.remark, 720, y); g.restore();
    });
    t.needsUpdate = true;
  };
  t.userData.draw(1); return t;
}

// ---------- notes for the memorial wall ----------
function notesAtlas() {
  return canvasTex(1024, 1024, (g) => {
    const R = rng(77), cols = ['#f6eccf', '#f8e7a6', '#f3d2d0', '#d6e6f0', '#e4efd5', '#ffffff'];
    for (let i = 0; i < 16; i++) {
      const x = (i % 4) * 256, y = Math.floor(i / 4) * 256;
      g.fillStyle = cols[i % cols.length]; g.fillRect(x + 4, y + 4, 248, 248);
      g.strokeStyle = ['#2a3a6a', '#4a2a2a', '#1f1f1f', '#2a4a2a'][i % 4]; g.lineWidth = 3; g.lineCap = 'round';
      const lines = 4 + Math.floor(R() * 4);
      for (let l = 0; l < lines; l++) { // handwriting-like scribbles (not readable text)
        g.beginPath(); let px = x + 24, py = y + 40 + l * 30; g.moveTo(px, py);
        const end = x + 60 + R() * 170;
        while (px < end) { px += 4 + R() * 6; g.lineTo(px, py + (R() - 0.5) * 12); }
        g.stroke();
      }
      if (i % 5 === 0) { g.fillStyle = '#c23b3b'; g.beginPath(); const cx = x + 200, cy = y + 210; g.moveTo(cx, cy + 14); g.bezierCurveTo(cx - 28, cy - 6, cx - 12, cy - 28, cx, cy - 12); g.bezierCurveTo(cx + 12, cy - 28, cx + 28, cy - 6, cx, cy + 14); g.fill(); }
    }
  });
}

// ================= KLIA TERMINAL (night) + MEMORIAL WALL =================
export function buildTerminal(root) {
  const G = at(new THREE.Group(), 0, 0, 0, root);
  const floorM = new THREE.MeshStandardMaterial({ color: '#cdbfa6', roughness: 0.28, metalness: 0.05 });
  at(mesh(new THREE.PlaneGeometry(140, 40).rotateX(-Math.PI / 2), floorM), 20, 0, 12, G);
  // floor tile seams
  const seams = []; for (let x = -50; x <= 90; x += 2.5) seams.push(new THREE.PlaneGeometry(0.03, 40).rotateX(-Math.PI / 2).translate(x, 0.004, 12)); for (let z = -6; z <= 32; z += 2.5) seams.push(new THREE.PlaneGeometry(140, 0.03).rotateX(-Math.PI / 2).translate(20, 0.004, z));
  at(mesh(mergeGeometries(seams), mat('#b3a68e', { rough: 0.5 }), { cast: false }), 0, 0, 0, G);
  at(mesh(new THREE.PlaneGeometry(140, 40).rotateX(Math.PI / 2), mat('#2a2622', { rough: 0.9 }), { cast: false }), 20, 9, 12, G); // ceiling
  // ceiling: timber slats and warm downlights
  const slats = []; for (let x = -50; x <= 90; x += 0.9) slats.push(new THREE.BoxGeometry(0.18, 0.35, 40).translate(x, 8.7, 12));
  at(mesh(mergeGeometries(slats), sm('#8a6a48', 0.75), { cast: false }), 0, 0, 0, G);
  for (let x = -40; x <= 80; x += 6) for (let z = -3; z <= 25; z += 7) at(glowSprite('#ffd9a0', 1.6), x, 8.4, z, G);
  // the glass wall over the apron (z = -6) with mullions
  const glass = new THREE.MeshStandardMaterial({ color: '#9fb6c8', transparent: true, opacity: 0.1, roughness: 0.05, metalness: 0.2, depthWrite: false });
  at(mesh(new THREE.PlaneGeometry(140, 9), glass, { cast: false, receive: false }), 20, 4.5, -6, G).userData.noAO = true;
  const mull = []; for (let x = -50; x <= 90; x += 3) mull.push(new THREE.BoxGeometry(0.12, 9, 0.18).translate(x, 4.5, -6)); for (const y of [0.05, 3.2, 6.4, 8.9]) mull.push(new THREE.BoxGeometry(140, 0.1, 0.18).translate(20, y, -6));
  at(mesh(mergeGeometries(mull), sm('#2c3036', 0.4, { metal: 0.6 })), 0, 0, 0, G);
  // columns with tree-like capitals
  for (const x of [-12, 12, 36, 60]) for (const z of [8, 22]) { at(mesh(cyl(0.45, 0.45, 8, 12), sm('#e8e2d6', 0.5)), x, 4, z, G); const cap = at(mesh(new THREE.ConeGeometry(2.4, 1.2, 12, 1, true), dblM(sm('#e8e2d6', 0.5))), x, 8.2, z, G); cap.rotation.x = Math.PI; }
  // seating along the glass
  const seatM = sm('#3c4654', 0.6), legM = sm('#8b9096', 0.35, { metal: 0.7 });
  for (let x = 2; x < 24; x += 7) { at(mesh(rbox(5.2, 0.12, 0.6, 0.04), seatM), x, 0.36, -3.6, G); at(mesh(rbox(5.2, 0.55, 0.1, 0.04), seatM), x, 0.68, -3.95, G); for (const dx of [-2.2, 2.2]) at(mesh(box(0.08, 0.3, 0.5), legM), x + dx, 0.15, -3.6, G); }
  // departures board on a pylon
  const dep = boardTex([
    { time: '00:15', flight: 'XX 000', to: 'SYDNEY', remark: 'DEPARTED' },
    { time: '00:25', flight: 'XX 000', to: 'DUBAI', remark: 'DEPARTED' },
    { time: '00:35', flight: 'MH 370', to: 'BEIJING', remark: 'DEPARTED', hi: true },
    { time: '00:50', flight: 'XX 000', to: 'TOKYO', remark: 'BOARDING' },
    { time: '01:05', flight: 'XX 000', to: 'LONDON', remark: 'GATE OPEN' },
    { time: '01:20', flight: 'XX 000', to: 'PARIS', remark: 'CHECK-IN' },
  ]);
  const pyl = at(new THREE.Group(), -7.5, 0, 1.5, G); pyl.rotation.y = 0.55;
  at(mesh(box(0.5, 3.2, 0.5), sm('#303640', 0.5)), 0, 1.6, 0, pyl);
  at(mesh(rbox(3.4, 2.2, 0.3, 0.05), sm('#1d2128', 0.4)), 0, 4.0, 0, pyl);
  at(mesh(new THREE.PlaneGeometry(3.2, 2.0), screenMat(dep, 1.1), { cast: false }), 0, 4.0, 0.16, pyl);
  // ---- apron outside (7 m below the hall floor) ----
  const AP = -7;
  at(mesh(new THREE.PlaneGeometry(1400, 800).rotateX(-Math.PI / 2), mat('#2b2d30', { rough: 0.85 })), 0, AP, -400, G);
  const tl = []; for (let x = -500; x < 500; x += 12) tl.push([x, -175]);
  tl.forEach(([x, z]) => at(glowSprite('#46ff86', 1.6), x, AP + 0.3, z, G));
  for (let x = -500; x < 500; x += 30) for (const z of [-158, -192]) at(glowSprite('#3b6bff', 2.2), x, AP + 0.4, z, G);
  const poles = [];
  for (const x of [-140, -60, 20, 100, 180]) { const pz = -110; at(mesh(cyl(0.4, 0.6, 30, 8), sm('#3a3f46', 0.6)), x, AP + 15, pz, G); at(mesh(box(5, 1.2, 1.2), sm('#3a3f46', 0.6)), x, AP + 30, pz, G); at(glowSprite('#fff1d0', 22), x, AP + 30, pz + 0.7, G); poles.push(V(x, AP + 29, pz + 2)); }
  for (let i = 0; i < 40; i++) at(glowSprite(i % 3 ? '#ffd27a' : '#ffffff', 4), -500 + i * 25, AP + 3 + (i % 4) * 4, -520 - (i % 5) * 40, G);
  const tower = at(new THREE.Group(), 160, AP, -620, G); at(mesh(cyl(5, 8, 120, 10), sm('#2a3038', 0.7)), 0, 60, 0, tower); at(mesh(cyl(14, 8, 16, 12), sm('#2e3846', 0.5, { emissive: '#4f7fbf', ei: 0.3 })), 0, 126, 0, tower); at(glowSprite('#ff3322', 8), 0, 137, 0, tower);
  // ---- memorial wall (east end of the hall) ----
  const MW = at(new THREE.Group(), 46, 0, -1, G);
  at(mesh(rbox(14, 4.6, 0.4, 0.05), sm('#ece6da', 0.8)), 0, 2.3, 0, MW);
  const atlas = notesAtlas(), R = rng(31);
  const noteGeo = new THREE.PlaneGeometry(0.34, 0.34), notes = [];
  for (let i = 0; i < 620; i++) {
    const x = (R() - 0.5) * 13.2, y = 0.5 + R() * 3.8;
    if (y > 2.12 && y < 2.8 && Math.abs(x - 0.2) < 1.35) continue; // leave room for the banner
    const k = Math.floor(R() * 16), g = noteGeo.clone(), uv = g.attributes.uv;
    for (let j = 0; j < uv.count; j++) uv.setXY(j, ((k % 4) + uv.getX(j)) / 4, (3 - Math.floor(k / 4) + uv.getY(j)) / 4);
    g.rotateZ((R() - 0.5) * 0.35); g.translate(x, y, 0.21 + R() * 0.012);
    notes.push(g);
  }
  at(mesh(mergeGeometries(notes), new THREE.MeshStandardMaterial({ map: atlas, roughness: 0.9, side: THREE.DoubleSide }), { cast: false }), 0, 0, 0, MW);
  const banner = canvasTex(1600, 260, (g, w, h) => { g.fillStyle = '#f7f3ea'; g.fillRect(0, 0, w, h); g.strokeStyle = '#a52a2e'; g.lineWidth = 10; g.strokeRect(14, 14, w - 28, h - 28); g.fillStyle = '#1f2d55'; g.font = '800 120px "Playfair Display"'; g.textAlign = 'center'; g.fillText('PRAY FOR MH370', w / 2, 170); });
  at(mesh(new THREE.PlaneGeometry(2.3, 0.374), new THREE.MeshStandardMaterial({ map: banner, roughness: 0.8 }), { cast: false }), 0.2, 2.46, 0.23, MW);
  // candles on the floor in front of the wall
  const candles = [], candleM = sm('#f3ead7', 0.6);
  for (let i = 0; i < 34; i++) {
    const x = (R() - 0.5) * 9, z = 0.6 + R() * 1.2; if (Math.abs(x) < 1.6 && z < 1.6) continue;
    const h = 0.12 + R() * 0.16; at(mesh(cyl(0.05, 0.05, h, 10), candleM), x, h / 2, z, MW);
    const f = at(glowSprite('#ffb54a', 0.32), x, h + 0.06, z, MW); candles.push({ f, x, z, h, ph: R() * 10 });
  }
  const candleLight = at(new THREE.PointLight('#ffae55', 6, 9, 1.6), 0, 0.6, 1.4, MW);
  return { G, dep, poles, MW, candles, candleLight, AP };
}
const dblM = m => { m.side = THREE.DoubleSide; return m; };

// ================= BEIJING ARRIVALS HALL =================
export function buildArrivals(root) {
  const G = at(new THREE.Group(), 0, 0, 0, root);
  at(mesh(new THREE.PlaneGeometry(40, 30).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#b9bcc0', roughness: 0.3 })), 0, 0, 0, G);
  at(mesh(new THREE.PlaneGeometry(40, 8), sm('#d9dcdf', 0.8)), 0, 4, -10, G); // front wall (behind camera)
  at(mesh(new THREE.PlaneGeometry(40, 8).rotateY(Math.PI), sm('#c9ccd0', 0.8)), 0, 4, 12, G); // back wall
  for (const s of [-1, 1]) at(mesh(new THREE.PlaneGeometry(30, 8).rotateY(-s * Math.PI / 2), sm('#c4c7cb', 0.8)), s * 20, 4, 0, G);
  at(mesh(new THREE.PlaneGeometry(40, 30).rotateX(Math.PI / 2), sm('#e4e6e8', 0.9), { cast: false }), 0, 7.5, 0, G);
  for (let x = -16; x <= 16; x += 4) for (let z = -8; z <= 10; z += 4) at(mesh(box(2.4, 0.05, 0.4), mat('#ffffff', { emissive: '#eef4ff', ei: 1.2 }), { cast: false }), x, 7.45, z, G);
  const arr = boardTex([
    { time: '05:55', flight: 'XX 000', to: 'SHANGHAI', remark: 'LANDED' },
    { time: '06:10', flight: 'XX 000', to: 'TOKYO', remark: 'LANDED' },
    { time: '06:30', flight: 'MH 370', to: 'KUALA LUMPUR', remark: 'DELAYED', hi: true, blink: true, remarkColor: '#ff5a4a' },
    { time: '06:45', flight: 'XX 000', to: 'SEOUL', remark: 'EXPECTED' },
    { time: '07:00', flight: 'XX 000', to: 'HONG KONG', remark: 'EXPECTED' },
  ], { title: 'ARRIVALS 到达' });
  at(mesh(rbox(7.6, 4.8, 0.3, 0.05), sm('#1d2128', 0.4)), 0, 4.6, 11.7, G).rotation.y = Math.PI;
  const scr = at(mesh(new THREE.PlaneGeometry(7.2, 4.5), screenMat(arr, 1.15), { cast: false }), 0, 4.6, 11.5, G); scr.rotation.y = Math.PI;
  // rows of linked seats facing -z (toward the front of the hall)
  const seatM = sm('#59626e', 0.5, { metal: 0.3 }), legM = sm('#9a9fa6', 0.35, { metal: 0.7 });
  const seats = [];
  for (const z of [1.0, 3.2, 5.4]) for (const x0 of [-4.6, 1.4]) {
    const row = at(new THREE.Group(), x0, 0, z, G); row.rotation.y = Math.PI;
    for (let i = 0; i < 4; i++) { const x = (i - 1.5) * 1.12; at(mesh(rbox(1.02, 0.08, 0.62, 0.03), seatM), x, 0.29 - 0.04, 0.05, row); at(mesh(rbox(1.02, 0.7, 0.07, 0.03), seatM), x, 0.62, -0.3, row); seats.push(V(x0 - x, 0, z - 0.05)); }
    at(mesh(box(4.6, 0.08, 0.1), legM), 0, 0.12, 0, row); for (const dx of [-1.9, 1.9]) at(mesh(box(0.08, 0.25, 0.5), legM), dx, 0.12, 0, row);
  }
  return { G, arr, seats };
}

// ================= AIR TRAFFIC CONTROL ROOM =================
export async function buildATC(root) {
  const G = at(new THREE.Group(), 0, 0, 0, root);
  await loadLand();
  at(mesh(new THREE.PlaneGeometry(26, 20).rotateX(-Math.PI / 2), sm('#1f2329', 0.9)), 0, 0, 0, G);
  at(mesh(new THREE.PlaneGeometry(26, 20).rotateX(Math.PI / 2), sm('#15181c', 0.95), { cast: false }), 0, 4.2, 0, G);
  for (const [x, z, ry, w] of [[0, -9, 0, 26], [0, 9, Math.PI, 26], [-13, 0, Math.PI / 2, 20], [13, 0, -Math.PI / 2, 20]]) at(mesh(new THREE.PlaneGeometry(w, 4.2).rotateY(ry), sm('#1b2430', 0.85)), x, 2.1, z, G);
  // big wall display at the front (z = -9)
  const wall = canvasTex(1024, 512, (g, w, h) => { g.fillStyle = '#04101a'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(80,160,200,0.35)'; for (let i = 0; i < 30; i++) { g.beginPath(); g.moveTo(Math.random() * w, Math.random() * h); g.lineTo(Math.random() * w, Math.random() * h); g.stroke(); } });
  at(mesh(new THREE.PlaneGeometry(12, 3), screenMat(wall, 0.6), { cast: false }), 0, 2.6, -8.95, G);
  // radar display texture: coast of the Malay Peninsula and the Gulf of Thailand, range rings, a sweep, targets
  const radar = canvasTex(1024, 1024, () => {});
  const LAND = await loadLand();
  const C = [104.5, 6.0], sc = 34; // px per degree
  const rxy = ([lon, lat]) => [512 + (lon - C[0]) * sc, 512 - (lat - C[1]) * sc];
  const targets = [ // [lon0, lat0, heading deg, speed deg/s on screen, label]
    [PLACES.IGARI[0] - 0.05, PLACES.IGARI[1] - 0.1, 25, 0.05, 'MAS370'], [100.5, 9.5, 140, 0.05, ''], [108.2, 3.0, 300, 0.05, ''], [106.2, 10.3, 220, 0.04, ''], [99.6, 2.6, 330, 0.04, ''],
  ];
  radar.userData.draw = (t, gone) => { // t: seconds relative to the moment MAS370's return stopped; gone: hide it once t > gone
    const g = radar.userData.g;
    g.fillStyle = '#020a07'; g.fillRect(0, 0, 1024, 1024);
    g.save(); g.beginPath(); g.arc(512, 512, 500, 0, 7); g.clip();
    const bg = g.createRadialGradient(512, 512, 0, 512, 512, 500); bg.addColorStop(0, '#062016'); bg.addColorStop(1, '#020c08'); g.fillStyle = bg; g.fillRect(0, 0, 1024, 1024);
    g.beginPath(); for (const f of LAND.features) { const gm = f.geometry; const polys = gm.type === 'Polygon' ? [gm.coordinates] : gm.coordinates; for (const p of polys) for (const ring of p) { if (!ring.some(([lo, la]) => lo > 90 && lo < 120 && la > -10 && la < 22)) continue; ring.forEach((pt, i) => { const [x, y] = rxy(pt); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.closePath(); } }
    g.fillStyle = 'rgba(40,110,70,0.25)'; g.fill('evenodd'); g.strokeStyle = 'rgba(90,220,140,0.6)'; g.lineWidth = 2; g.stroke();
    g.strokeStyle = 'rgba(90,220,140,0.22)'; g.lineWidth = 1.5; for (let r = 100; r <= 500; r += 100) { g.beginPath(); g.arc(512, 512, r, 0, 7); g.stroke(); }
    for (let a = 0; a < 12; a++) { g.beginPath(); g.moveTo(512, 512); g.lineTo(512 + Math.cos(a * Math.PI / 6) * 500, 512 + Math.sin(a * Math.PI / 6) * 500); g.stroke(); }
    // IGARI waypoint marker
    { const [x, y] = rxy(PLACES.IGARI); g.strokeStyle = 'rgba(150,230,180,0.8)'; g.beginPath(); g.moveTo(x, y - 10); g.lineTo(x + 9, y + 6); g.lineTo(x - 9, y + 6); g.closePath(); g.stroke(); g.fillStyle = 'rgba(150,230,180,0.8)'; g.font = '600 20px monospace'; g.fillText('IGARI', x + 12, y + 20); }
    const sweep = (t * 1.6) % (Math.PI * 2);
    const gr = g.createConicGradient ? g.createConicGradient(sweep - 0.9, 512, 512) : null;
    if (gr) { gr.addColorStop(0, 'rgba(80,255,150,0)'); gr.addColorStop(0.14, 'rgba(80,255,150,0.22)'); gr.addColorStop(0.1433, 'rgba(80,255,150,0)'); g.fillStyle = gr; g.fillRect(0, 0, 1024, 1024); }
    g.strokeStyle = 'rgba(140,255,190,0.85)'; g.lineWidth = 3; g.beginPath(); g.moveTo(512, 512); g.lineTo(512 + Math.cos(sweep) * 500, 512 + Math.sin(sweep) * 500); g.stroke();
    targets.forEach(([lo, la, hd, sp, label], i) => {
      const hr = hd * Math.PI / 180, pos = [lo + Math.sin(hr) * sp * t, la + Math.cos(hr) * sp * t];
      if (label && t > gone) return;
      const [x, y] = rxy(pos); const ang = Math.atan2(y - 512, x - 512); let since = (sweep - ang) % (Math.PI * 2); if (since < 0) since += Math.PI * 2;
      const bright = 0.35 + 0.65 * Math.exp(-since * 0.9);
      g.fillStyle = `rgba(160,255,200,${bright})`; g.fillRect(x - 7, y - 7, 14, 14);
      for (let k = 1; k <= 4; k++) { g.fillStyle = `rgba(120,230,170,${0.35 - k * 0.07})`; g.fillRect(x - Math.sin(hr) * k * 14 - 3, y + Math.cos(hr) * k * 14 - 3, 6, 6); }
      g.strokeStyle = `rgba(160,255,200,${0.6 * bright})`; g.lineWidth = 2; g.beginPath(); g.moveTo(x + 8, y - 8); g.lineTo(x + 34, y - 34); g.stroke();
      g.font = '700 26px monospace'; g.fillStyle = label ? `rgba(255,120,110,${0.55 + 0.45 * bright})` : `rgba(160,255,200,${0.7 * bright})`;
      if (label) { g.fillText(label, x + 38, y - 40); g.font = '600 22px monospace'; g.fillText('350  B772', x + 38, y - 14); }
      else { g.font = '600 20px monospace'; g.fillText('···', x + 38, y - 38); }
    });
    g.restore();
    g.strokeStyle = '#1d2a24'; g.lineWidth = 14; g.beginPath(); g.arc(512, 512, 505, 0, 7); g.stroke();
    radar.needsUpdate = true;
  };
  radar.userData.draw(0, Infinity);
  // consoles: two rows of desks facing -z, each with a radar screen
  const deskM = sm('#2c3138', 0.6), topM = sm('#3a4048', 0.4), consoles = [];
  for (const [row, z] of [[0, -3], [1, 1.5]]) for (let i = 0; i < 4; i++) {
    const x = -7.2 + i * 4.8, C2 = at(new THREE.Group(), x, 0, z, G);
    at(mesh(box(4.2, 0.74, 1.3), deskM), 0, 0.37, 0, C2); at(mesh(box(4.3, 0.05, 1.4), topM), 0, 0.765, 0, C2);
    const mon = at(new THREE.Group(), 0, 0.79, -0.42, C2);
    at(mesh(rbox(1.5, 1.5, 0.12, 0.03), sm('#121519', 0.4)), 0, 0.82, 0, mon);
    const scrM = (row === 1 && i === 1) ? screenMat(radar, 1.25) : screenMat(radar, 0.9);
    const sc2 = at(mesh(new THREE.PlaneGeometry(1.38, 1.38), scrM, { cast: false }), 0, 0.82, 0.065, mon);
    at(mesh(box(0.1, 0.3, 0.1), sm('#121519', 0.4)), 0, 0.15, 0, mon);
    for (const s of [-1, 1]) { const side = at(mesh(rbox(0.9, 0.6, 0.08, 0.02), sm('#121519', 0.4)), s * 1.25, 0.55, 0.05, mon); side.rotation.y = -s * 0.35; at(mesh(new THREE.PlaneGeometry(0.8, 0.5), screenMat(wall, 0.7), { cast: false }), 0, 0, 0.045, side); }
    const glow = at(new THREE.PointLight('#53d89a', 2.2, 3.2, 1.8), 0, 1.6, 0.25, C2);
    // radio panel + push-to-talk + gooseneck mic
    const panel = at(new THREE.Group(), 0.75, 0.79, 0.25, C2);
    at(mesh(box(0.55, 0.06, 0.32), sm('#1a1d22', 0.5)), 0, 0.03, 0, panel);
    const ptt = at(mesh(cyl(0.05, 0.05, 0.04, 14), sm('#3a3f45', 0.5)), -0.12, 0.08, 0.06, panel);
    const tx = at(mesh(cyl(0.022, 0.022, 0.02, 10), mat('#3a0d0d', { emissive: '#ff2a1a', ei: 0 })), 0.06, 0.07, -0.06, panel);
    const rx = at(mesh(cyl(0.022, 0.022, 0.02, 10), mat('#0d2a14', { emissive: '#30ff70', ei: 0 })), 0.14, 0.07, -0.06, panel);
    const meter = []; for (let k = 0; k < 8; k++) meter.push(at(mesh(box(0.02, 0.012, 0.05), mat('#102a18', { emissive: '#40ff80', ei: 0 }), { cast: false }), 0.0 + k * 0.03, 0.066, 0.06, panel));
    const neck = at(new THREE.Group(), 0.2, 0.06, -0.1, panel); const nk = at(mesh(cyl(0.012, 0.012, 0.36, 6), sm('#2a2a2a', 0.4)), 0, 0.18, 0, neck); neck.rotation.x = 0.35; at(mesh(cyl(0.03, 0.025, 0.08, 10), sm('#111', 0.4)), 0, 0.38, 0.03, neck).rotation.x = 1.1;
    consoles.push({ C: C2, x, z, glow, ptt, tx, rx, meter, panel, mon, scr: sc2 });
  }
  // chairs
  const chairs = consoles.map(c => { const ch = at(new THREE.Group(), c.x - 0.2, 0, c.z + 0.85, G); at(mesh(rbox(0.7, 0.1, 0.62, 0.04), sm('#22262b', 0.7)), 0, 0.25, 0, ch); at(mesh(rbox(0.66, 0.75, 0.1, 0.04), sm('#22262b', 0.7)), 0, 0.68, 0.32, ch); at(mesh(cyl(0.04, 0.04, 0.2, 8), sm('#666', 0.4)), 0, 0.1, 0, ch); return ch; });
  return { G, radar, consoles, chairs };
}

// ================= PRESS BRIEFING ROOM =================
export function buildPress(root) {
  const G = at(new THREE.Group(), 0, 0, 0, root);
  at(mesh(new THREE.PlaneGeometry(24, 20).rotateX(-Math.PI / 2), sm('#3b3533', 0.9)), 0, 0, 0, G);
  const back = canvasTex(1600, 600, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#1b2a4a'); gr.addColorStop(1, '#0f1a30'); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(255,255,255,0.9)'; g.font = '700 70px "Playfair Display"'; g.textAlign = 'center'; g.font = '700 24px "Playfair Display"'; g.fillText('MEDIA BRIEFING', w * 0.655, 250); g.fillStyle = '#a52a2e'; g.fillRect(w * 0.655 - 70, 264, 140, 3); });
  at(mesh(new THREE.PlaneGeometry(14, 5.2), new THREE.MeshStandardMaterial({ map: back, roughness: 0.85 })), 0, 2.6, -4, G);
  // stage, table, podium with a cluster of microphones
  at(mesh(box(12, 0.35, 4), sm('#2a2424', 0.8)), 0, 0.175, -2.2, G);
  at(mesh(rbox(6, 0.08, 1.1, 0.03), sm('#e9e4da', 0.8)), 0, 0.35 + 0.78, -2.9, G);
  at(mesh(box(6, 0.75, 0.05), sm('#1c2a48', 0.8)), 0, 0.35 + 0.38, -2.4, G);
  const pod = at(new THREE.Group(), 2.3, 0.35, -1.3, G);
  at(mesh(rbox(1.0, 1.15, 0.6, 0.04), sm('#5a3a26', 0.6)), 0, 0.575, 0, pod);
  at(mesh(rbox(1.1, 0.06, 0.7, 0.02), sm('#6a4a32', 0.6)), 0, 1.18, -0.02, pod);
  const R = rng(4), micCols = ['#c43030', '#2a62c4', '#f0f0f0', '#1f1f1f', '#e0b020', '#2aa05a', '#7a2ac4', '#1f1f1f'];
  for (let i = 0; i < 9; i++) { const m = at(new THREE.Group(), (R() - 0.5) * 0.5, 1.21, 0.18 + R() * 0.1, pod); m.rotation.x = 0.6 + R() * 0.4; m.rotation.z = (R() - 0.5) * 0.8; at(mesh(cyl(0.01, 0.01, 0.3, 5), sm('#222', 0.4)), 0, 0.15, 0, m); at(mesh(rbox(0.07, 0.07, 0.07, 0.02), sm(micCols[i % micCols.length], 0.5)), 0, 0.32, 0, m); }
  // reporters' camera flashes
  const flashes = Array.from({ length: 6 }, () => at(glowSprite('#f4f8ff', 2.4), 0, 0, 0, G));
  const flashLight = at(new THREE.PointLight('#eef4ff', 0, 14, 1.5), 0, 2.2, 3, G);
  const tripod = at(new THREE.Group(), -3.2, 0, 3.2, G); for (let k = 0; k < 3; k++) { const l = at(mesh(cyl(0.02, 0.02, 1.6, 5), sm('#222', 0.4)), Math.cos(k * 2.1) * 0.25, 0.75, Math.sin(k * 2.1) * 0.25, tripod); l.rotation.set(Math.sin(k * 2.1) * 0.3, 0, -Math.cos(k * 2.1) * 0.3); } at(mesh(rbox(0.35, 0.35, 0.8, 0.04), sm('#1b1b1d', 0.4)), 0, 1.65, 0, tripod); at(mesh(cyl(0.11, 0.12, 0.3, 12), sm('#111', 0.3)), 0, 1.68, -0.5, tripod).rotation.x = Math.PI / 2;
  tripod.rotation.y = 0.5;
  return { G, pod, flashes, flashLight };
}

// ================= MAP TABLE =================
export function buildMapRoom(root, chart) {
  const G = at(new THREE.Group(), 0, 0, 0, root);
  at(mesh(new THREE.PlaneGeometry(20, 20).rotateX(-Math.PI / 2), sm('#3a2a1e', 0.85)), 0, 0, 0, G);
  for (const [x, z, ry] of [[0, -6, 0], [-6, 0, Math.PI / 2]]) at(mesh(new THREE.PlaneGeometry(20, 6).rotateY(ry), sm('#4a3a2c', 0.9)), x, 3, z, G);
  const W = 2.6, D = W * 1960 / 1680, TH = 0.82;
  const wood = sm('#6b4a30', 0.55);
  at(mesh(rbox(W + 0.5, 0.1, D + 0.5, 0.03), wood), 0, TH - 0.05, 0, G);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) at(mesh(box(0.12, TH - 0.1, 0.12), wood), sx * (W / 2 + 0.1), (TH - 0.1) / 2, sz * (D / 2 + 0.1), G);
  const paper = at(mesh(new THREE.PlaneGeometry(W, D).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: chart.tex, roughness: 0.92 }), { cast: false }), 0, TH + 0.003, 0, G);
  // pins (map up = -z) and a lamp
  const toTable = ([lon, lat]) => { const x = ((lon - 52) / 74) * W - W / 2, z = ((44 - lat) / 86) * D - D / 2; return V(x, TH, z); };
  const pins = {};
  for (const [k, c] of [['KL', '#a52a2e'], ['BEIJING', '#1f2d55'], ['LASTRADAR', '#a52a2e']]) { const p = toTable(PLACES[k]); const g2 = at(new THREE.Group(), p.x, TH, p.z, G); at(mesh(cyl(0.004, 0.004, 0.06, 5), sm('#bbb', 0.3, { metal: 0.8 })), 0, 0.03, 0, g2); at(mesh(new THREE.SphereGeometry(0.022, 10, 8), sm(c, 0.4)), 0, 0.065, 0, g2); pins[k] = g2; }
  const lamp = at(new THREE.Group(), -1.7, 0, -1.6, G);
  at(mesh(cyl(0.03, 0.03, 2.0, 8), sm('#2a2522', 0.4, { metal: 0.6 })), 0, 1.0, 0, lamp); at(mesh(cyl(0.2, 0.2, 0.04, 12), sm('#2a2522', 0.4)), 0, 0.02, 0, lamp);
  const shade2 = at(mesh(new THREE.ConeGeometry(0.28, 0.3, 14, 1, true), dblM(sm('#2f4a3a', 0.5))), 0.25, 1.95, 0.2, lamp); shade2.rotation.z = -0.5;
  at(glowSprite('#ffd9a0', 0.5), 0.3, 1.86, 0.23, lamp);
  return { G, toTable, pins, TH, W, D };
}

// ================= 777 CABIN (economy, 3-3-3, night lighting) =================
// sized to the blocky passengers (who are wider than real people): seat pitch across 1.1, rows 1.15 apart.
export const CAB = { seatW: 1.1, pitch: 1.15, seatTop: 0.3, blocks: [-4.3, 0, 4.3], aisles: [-2.15, 2.15], rows: 9, wall: 6.4 };
export function buildCabin(root) {
  const G = at(new THREE.Group(), 0, 0, 0, root);
  const L = CAB.rows * CAB.pitch + 6, z0 = -2;
  at(mesh(new THREE.PlaneGeometry(CAB.wall * 2, L).rotateX(-Math.PI / 2), sm('#2b3040', 0.95)), 0, 0, z0 + L / 2 - 3, G); // carpet
  for (const ax of CAB.aisles) at(mesh(new THREE.PlaneGeometry(0.06, L).rotateX(-Math.PI / 2), mat('#6a5a3a', { emissive: '#ffcf7a', ei: 0.6 }), { cast: false }), ax, 0.004, z0 + L / 2 - 3, G);
  // curved side walls and the ceiling
  const shell = new THREE.CylinderGeometry(1, 1, L, 40, 1, true, -Math.PI * 0.5, Math.PI);
  const wallM = new THREE.MeshStandardMaterial({ color: '#e8e4dc', roughness: 0.85, side: THREE.BackSide });
  const sh = at(mesh(shell, wallM), 0, 1.0, z0 + L / 2 - 3, G); sh.scale.set(CAB.wall, 1, 2.3); sh.rotation.set(-Math.PI / 2, 0, 0);
  for (const s of [-1, 1]) at(mesh(new THREE.PlaneGeometry(L, 1.0).rotateY(-s * Math.PI / 2), sm('#e8e4dc', 0.85)), s * CAB.wall, 0.5, z0 + L / 2 - 3, G);
  // windows with half-drawn shades along both walls
  const winM = new THREE.MeshStandardMaterial({ color: '#0b1630', emissive: '#14244a', emissiveIntensity: 0.4, roughness: 0.2 });
  const shadeM = sm('#d9d4c8', 0.8);
  for (let r = 0; r < CAB.rows; r++) for (const s of [-1, 1]) { const z = z0 + r * CAB.pitch + 0.2; const w = at(mesh(rbox(0.06, 0.5, 0.36, 0.06), winM, { cast: false }), s * (CAB.wall - 0.14), 1.45, z, G); w.rotation.z = s * 0.25; const sd = at(mesh(box(0.065, 0.22, 0.37), shadeM, { cast: false }), s * (CAB.wall - 0.135), 1.62, z, G); sd.rotation.z = s * 0.25; }
  // overhead bins with warm light strips underneath, centre bins over the middle block
  const binM = sm('#d9d5cc', 0.75);
  for (const s of [-1, 1]) { at(mesh(rbox(1.6, 0.6, L, 0.08), binM), s * (CAB.wall - 1.15), 2.45, z0 + L / 2 - 3, G); at(mesh(box(0.05, 0.03, L), mat('#ffd28a', { emissive: '#ffcf8a', ei: 1.6 }), { cast: false }), s * (CAB.wall - 1.95), 2.14, z0 + L / 2 - 3, G); }
  at(mesh(rbox(3.0, 0.55, L, 0.08), binM), 0, 2.62, z0 + L / 2 - 3, G);
  for (const s of [-1, 1]) at(mesh(box(0.04, 0.03, L), mat('#9b8cff', { emissive: '#8f7cff', ei: 1.4 }), { cast: false }), s * 1.52, 2.34, z0 + L / 2 - 3, G);
  at(mesh(new THREE.PlaneGeometry(CAB.wall * 2, L).rotateX(Math.PI / 2), mat('#b8b4cc', { emissive: '#4a3f8a', ei: 0.12 }), { cast: false }), 0, 3.05, z0 + L / 2 - 3, G);
  // seats: rows along +z, facing -z (toward the front, where the camera starts)
  const fab = sm('#2f3b63', 0.85), fabD = sm('#25304f', 0.85), cover = sm('#f1efe9', 0.8), frame = sm('#8b9096', 0.35, { metal: 0.6 }), arm = sm('#4b5160', 0.5);
  const seatGeo = { cush: rbox(1.02, 0.14, 0.62, 0.05), back: rbox(1.02, 1.08, 0.16, 0.06), head: rbox(0.8, 0.26, 0.04, 0.02), arm: rbox(0.07, 0.08, 0.6, 0.02), leg: box(0.06, 0.24, 0.06), screen: rbox(0.36, 0.24, 0.03, 0.02) };
  const seatPos = [];
  const scrTex = canvasTex(256, 160, (g, w, h) => { const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#1d3b6a'); gr.addColorStop(1, '#0d1a33'); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(255,255,255,0.7)'; g.lineWidth = 3; g.beginPath(); g.arc(60, 110, 40, Math.PI, 2 * Math.PI); g.stroke(); g.beginPath(); g.moveTo(40, 120); g.quadraticCurveTo(130, 20, 220, 60); g.setLineDash([8, 8]); g.stroke(); g.fillStyle = '#fff'; g.beginPath(); g.arc(150, 46, 6, 0, 7); g.fill(); });
  const scrM = screenMat(scrTex, 0.9);
  for (let r = 0; r < CAB.rows; r++) for (const bx of CAB.blocks) for (let k = -1; k <= 1; k++) {
    const x = bx + k * CAB.seatW, z = z0 + r * CAB.pitch, S = at(new THREE.Group(), x, 0, z, G);
    at(mesh(seatGeo.cush, fab), 0, CAB.seatTop - 0.07, 0, S);
    const bk = at(mesh(seatGeo.back, fabD), 0, CAB.seatTop + 0.5, 0.36, S); bk.rotation.x = 0.1;
    at(mesh(seatGeo.head, cover, { cast: false }), 0, CAB.seatTop + 0.9, 0.27, S).rotation.x = 0.1;
    at(mesh(seatGeo.screen, scrM, { cast: false }), 0, CAB.seatTop + 0.66, 0.45, S).rotation.set(0.1, Math.PI, 0); // seat-back screen for the row behind
    for (const s of [-1, 1]) if (k === s || true) { const a = at(mesh(seatGeo.arm, arm), s * 0.55, CAB.seatTop + 0.2, 0.02, S); }
    for (const s of [-1, 1]) at(mesh(seatGeo.leg, frame), s * 0.42, 0.12, -0.05, S);
    seatPos.push({ r, x, z, block: bx, k });
  }
  // galley curtain at the front
  at(mesh(new THREE.PlaneGeometry(CAB.wall * 2, 3).rotateY(0), sm('#3a2f5c', 0.9)), 0, 1.5, z0 - 2.4, G);
  return { G, seatPos, z0, L };
}

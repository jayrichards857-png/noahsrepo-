// Sets for the George Smith Short: a stretch of New Bond Street in September 1897 and a London police court.
//   The street runs along z: carriageway |x| < 4.4, pavements to |x| = 8.4, then the shopfronts. Shops carry generic trade
//   names only; No. 165 (the address in the accounts of the crash) is on the west side at z = 2 and has a breakable window.
//   The terrace is representative (Georgian brick, stucco and stone over Victorian shopfronts), not a survey of the street.
// Rule against flicker: no two surfaces share a plane while facing the same way; trims stand proud by at least 5 mm.
import { THREE, mesh, box, cyl, at, rng, V, rbox, mat, shade, mergeGeometries } from './engine.js';
const sm = (c, rough = 0.8, extra = {}) => mat(c, { rough, flat: false, ...extra });
export const S = { slots: {} };
export const KERB = 4.4, WALL = 8.4, PAVE = 0.13, Z165 = 2.0, COURT = V(3000, 0, 0);
export const LAMPS = [];                                                         // [x, z] of every gas lamp
const noClip = m => { m.userData.noClip = true; return m; };
const canvas = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return c; };
const tex = (c, rx = 0, ry = 0) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rx) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); } return t; };
const tm = (t, rough = 0.85, extra = {}) => new THREE.MeshStandardMaterial({ map: t, roughness: rough, ...extra });
const speck = (g, w, h, n, cols, r, a = 1, b = 3) => { for (let i = 0; i < n; i++) { g.fillStyle = cols[Math.floor(r() * cols.length)]; const s = a + r() * (b - a); g.fillRect(r() * w, r() * h, s, s); } };
const M4 = (x, y, z, ry = 0, sx = 1, sy = 1, sz = 1) => new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, ry, 0)), V(sx, sy, sz));
const FRONTMATS = [];   // [material, night intensity, day intensity]
export const lightWindows = k => FRONTMATS.forEach(([m, n, d]) => { m.emissiveIntensity = d + (n - d) * k; });

// ---- facades: a grid of sash windows in brick, stucco or stone, with a matching map of the lit ones ----
function facade(kind, cols, floors, seed) {
  const r = rng(seed), W = 640, FH = 200, H = floors * FH, cw = W / cols;
  const base = { stock: '#a08a62', red: '#8e4a38', stucco: '#ddd2ba', stone: '#c4b8a0', grey: '#9a948a' }[kind], trim = { stock: '#d8ccb0', red: '#dccfb4', stucco: '#efe7d4', stone: '#d6ccb6', grey: '#c8c2b4' }[kind];
  const lit = [];
  const day = canvas(W, H, g => { g.fillStyle = base; g.fillRect(0, 0, W, H);
    if (kind === 'stock' || kind === 'red' || kind === 'grey') for (let y = 0, k = 0; y < H; y += 10, k++) { for (let x = (k % 2) * -13; x < W; x += 26) { const v = r(); g.fillStyle = v < 0.5 ? `rgba(40,20,10,${0.05 + v * 0.22})` : `rgba(255,230,190,${(v - 0.5) * 0.2})`; g.fillRect(x + 1, y + 1, 24, 8); } g.fillStyle = 'rgba(230,220,200,0.16)'; g.fillRect(0, y, W, 1.4); }
    else { for (let y = 0; y < H; y += 40) { g.fillStyle = 'rgba(60,45,30,0.10)'; g.fillRect(0, y, W, 2); } speck(g, W, H, 900, ['rgba(70,50,30,0.06)', 'rgba(255,250,235,0.10)'], r, 2, 6); }
    const soot = g.createLinearGradient(0, 0, 0, H); soot.addColorStop(0, 'rgba(30,24,20,0.30)'); soot.addColorStop(0.4, 'rgba(30,24,20,0.08)'); soot.addColorStop(1, 'rgba(30,24,20,0.16)'); g.fillStyle = soot; g.fillRect(0, 0, W, H);
    for (let f = 0; f < floors; f++) for (let c = 0; c < cols; c++) { const first = f === floors - 1, ww = cw * 0.44, wh = FH * (first ? 0.70 : f === 0 ? 0.48 : 0.6), x = c * cw + (cw - ww) / 2, y = f * FH + (first ? 34 : 44);
      g.fillStyle = trim; g.fillRect(x - 12, y - 12, ww + 24, wh + 22); if (first) { g.beginPath(); g.moveTo(x - 24, y - 10); g.lineTo(x + ww / 2, y - 32); g.lineTo(x + ww + 24, y - 10); g.fill(); } else g.fillRect(x - 18, y - 20, ww + 36, 9);
      g.fillStyle = 'rgba(30,20,10,0.35)'; g.fillRect(x - 3, y - 3, ww + 6, wh + 6);
      const gl = g.createLinearGradient(x, y, x + ww * 0.6, y + wh); gl.addColorStop(0, '#8497a4'); gl.addColorStop(0.45, '#46545e'); gl.addColorStop(1, '#2a333a'); g.fillStyle = gl; g.fillRect(x, y, ww, wh);
      if (r() < 0.55) { g.fillStyle = 'rgba(236,226,204,0.55)'; g.fillRect(x, y, ww * 0.2, wh); g.fillRect(x + ww * 0.8, y, ww * 0.2, wh); } if (r() < 0.3) { g.fillStyle = 'rgba(226,212,180,0.8)'; g.fillRect(x, y, ww, wh * (0.2 + r() * 0.3)); }
      g.fillStyle = '#efe8d8'; g.fillRect(x, y + wh / 2 - 3, ww, 6); g.fillRect(x + ww / 2 - 2, y, 4, wh); g.strokeStyle = '#efe8d8'; g.lineWidth = 6; g.strokeRect(x + 1, y + 1, ww - 2, wh - 2); if (r() < 0.16) lit.push([x, y, ww, wh]); } });
  const em = canvas(W, H, g => { g.fillStyle = '#000'; g.fillRect(0, 0, W, H); for (const [x, y, w, h] of lit) { const q = g.createLinearGradient(0, y, 0, y + h); q.addColorStop(0, '#e8a850'); q.addColorStop(1, '#a86a28'); g.fillStyle = q; g.fillRect(x + 5, y + 5, w - 10, h - 10); g.fillStyle = '#1a0e06'; g.fillRect(x, y + h / 2 - 3, w, 6); g.fillRect(x + w / 2 - 2, y, 4, h); } });
  return { map: tex(day), em: tex(em), base, trim };
}
// ---- a shop's back wall: shelves of goods ----
function shelves(seed, cols) { const r = rng(seed); return tex(canvas(512, 320, (g, w, h) => { g.fillStyle = '#4a3222'; g.fillRect(0, 0, w, h); for (let y = 0; y < 4; y++) { const Y = y * 80; g.fillStyle = '#2a1a10'; g.fillRect(0, Y + 4, w, 66); for (let x = 6; x < w - 20;) { const bw = 14 + r() * 30, bh = 26 + r() * 32; g.fillStyle = cols[Math.floor(r() * cols.length)]; g.fillRect(x, Y + 70 - bh, bw, bh); g.fillStyle = 'rgba(255,255,255,0.16)'; g.fillRect(x + 2, Y + 72 - bh, 3, bh - 4); x += bw + 5; } g.fillStyle = '#7a5432'; g.fillRect(0, Y + 70, w, 8); } })); }
const fasciaTex = (name, no, bg, fg, w) => tex(canvas(1024, Math.round(1024 * 0.68 / w), (g, W, H) => { g.fillStyle = bg; g.fillRect(0, 0, W, H); g.strokeStyle = fg; g.globalAlpha = 0.7; g.lineWidth = 4; g.strokeRect(12, 10, W - 24, H - 20); g.globalAlpha = 1; g.fillStyle = fg; g.textBaseline = 'middle'; g.textAlign = 'center'; g.font = `800 ${Math.round(H * 0.56)}px "Playfair Display"`; g.letterSpacing = '9px'; g.fillText(name, W / 2, H * 0.53, W - 270); g.letterSpacing = '0px'; g.font = `700 ${Math.round(H * 0.4)}px "Playfair Display"`; g.fillText(no, 74, H * 0.53); g.fillText(no, W - 74, H * 0.53); }));

const TRADES = ['HATTER', 'TAILORS', 'JEWELLER', 'PERFUMER', 'BOOTMAKER', 'GLOVES & HOSIERY', 'STATIONER', 'PUBLISHERS', 'TEA & COFFEE', 'FINE ART', 'SILVERSMITH', 'CHEMIST', 'TOBACCONIST', 'COURT DRESSMAKER', 'MILLINER', 'BOOKSELLER', 'GUNMAKER', 'CONFECTIONER', 'FURRIER', 'WATCHMAKER', 'PIANOFORTES', 'UMBRELLAS', 'LACE & SILKS', 'WINE MERCHANT'];
const SHOPCOL = [['#17352a', '#e8c868'], ['#16161a', '#e8c868'], ['#5a1c1c', '#f0dca0'], ['#1a2a4a', '#ecd890'], ['#e6dcc2', '#5a1c1c'], ['#3a2618', '#ecd090'], ['#28413a', '#f2e8cc'], ['#4a2440', '#ecd8a0']];
const BLINDS = [['#c8b48a', '#f0e6cc'], ['#8a3a2c', '#f0e4cc'], ['#3a5a4a', '#ece4cc'], ['#4a5a78', '#eee6d2']];

function buildStreet(root) {
  const street = S.street = new THREE.Group(); root.add(street); const r = rng(1897);
  // ---- ground ----
  const setts = canvas(512, 512, (g, w, h) => { g.fillStyle = '#4c4a48'; g.fillRect(0, 0, w, h); for (let y = 0, k = 0; y < h; y += 16, k++) for (let x = (k % 2) * -16; x < w; x += 32) { const v = r(); g.fillStyle = `rgb(${96 + v * 36},${93 + v * 34},${88 + v * 32})`; g.fillRect(x + 1.5, y + 1.5, 29, 13); } speck(g, w, h, 700, ['rgba(40,28,18,0.25)', 'rgba(190,170,140,0.12)'], r, 2, 6); });
  const flags = canvas(512, 512, (g, w, h) => { g.fillStyle = '#6e675a'; g.fillRect(0, 0, w, h); for (let y = 0, k = 0; y < h; y += 64, k++) { for (let x = -((k * 47) % 100); x < w; ) { const bw = 74 + r() * 60, v = r(); g.fillStyle = `rgb(${156 + v * 26},${146 + v * 24},${126 + v * 22})`; g.fillRect(x + 1.5, y + 1.5, bw - 3, 61); x += bw; } } speck(g, w, h, 900, ['rgba(60,50,36,0.12)', 'rgba(230,220,196,0.12)'], r, 1, 4); });
  const flat = (w, d, m, x, y, z) => { const p = new THREE.PlaneGeometry(w, d); p.rotateX(-Math.PI / 2); return at(mesh(p, m, { cast: false }), x, y, z, street); };
  S.roadMat = tm(tex(setts, 4, 72), 0.96); flat(8.9, 172, S.roadMat, 0, 0, -34); flat(700, 700, sm('#4a4238', 0.95), 0, -0.06, -34);
  for (const s of [-1, 1]) { const pm = tm(tex(flags, 1.6, 76), 0.85); const b = at(mesh(box(4.6, 0.33, 172), sm('#8a8272', 0.9), { cast: false }), s * 6.75, PAVE - 0.17, -34, street); b.position.y = PAVE - 0.17; b.visible = false;
    flat(WALL + 0.6 - KERB - 0.1, 172, pm, s * (KERB + 0.1 + (WALL + 0.6 - KERB - 0.1) / 2), PAVE, -34); at(mesh(box(0.3, 0.24, 172), sm('#a49c8e', 0.8)), s * (KERB + 0.15), PAVE + 0.006 - 0.12, -34, street);
    flat(0.34, 172, sm('#4c443c', 0.6), s * (KERB - 0.19), 0.006, -34); }                                 // the gutter
  // ---- facades and shops ----
  const FAC = [facade('stock', 3, 3, 1), facade('stock', 4, 4, 2), facade('red', 3, 4, 3), facade('red', 4, 3, 4), facade('stucco', 3, 3, 5), facade('stucco', 4, 4, 6), facade('stone', 3, 4, 7), facade('stone', 4, 3, 8), facade('grey', 3, 3, 9), facade('stock', 3, 4, 10)];
  const FL = [3, 4, 4, 3, 3, 4, 4, 3, 3, 4], COLS = [3, 4, 3, 4, 3, 4, 3, 4, 3, 3];
  const facM = FAC.map(f => { const m = tm(f.map, 0.85, { emissive: new THREE.Color('#ffffff'), emissiveMap: f.em, emissiveIntensity: 0 }); FRONTMATS.push([m, 1.15, 0]); return m; });
  const sideM = { stock: sm('#8c7a58', 0.9), red: sm('#7a4234', 0.9), stucco: sm('#c8bea6', 0.9), stone: sm('#b0a690', 0.9), grey: sm('#88827a', 0.9) }, KIND = ['stock', 'stock', 'red', 'red', 'stucco', 'stucco', 'stone', 'stone', 'grey', 'stock'];
  const trimM = {}; const trim = c => trimM[c] || (trimM[c] = sm(c, 0.8));
  const slate = sm('#4a4e58', 0.75), pot = sm('#a05a3a', 0.85), stackM = sm('#6e5a44', 0.95), glassD = new THREE.MeshStandardMaterial({ color: '#a8bcc4', roughness: 0.06, metalness: 0.25, transparent: true, opacity: 0.22, depthWrite: false });
  const shelfM = [['#b8925a', '#8a3a2c', '#e0d2ae', '#4a6a5a'], ['#e8dcc0', '#c8a040', '#6a2a3a', '#2a4a6a'], ['#caa060', '#5a3a2a', '#d8c8a0', '#8a5a7a'], ['#f0e6d0', '#a03a2a', '#3a5a7a', '#c8a860']].map((c, i) => { const t = shelves(40 + i, c); const m = tm(t, 0.8, { emissive: new THREE.Color('#ffc880'), emissiveMap: t, emissiveIntensity: 0.4 }); FRONTMATS.push([m, i === 1 ? 0.9 : 0.16, 0.5]); return m; });
  const floorM = sm('#5a4230', 0.8), partyM = sm('#5a4838', 0.9);
  const bag = new Map(); const put = (grp, m, geo, x, y, z, rx = 0) => { if (rx) geo.rotateX(rx); geo.translate(x, y, z); grp.updateMatrixWorld(true); geo.applyMatrix4(grp.matrixWorld); if (geo.index) geo = geo.toNonIndexed(); for (const k of Object.keys(geo.attributes)) if (!['position', 'normal', 'uv'].includes(k)) geo.deleteAttribute(k); if (!bag.has(m)) bag.set(m, []); bag.get(m).push(geo); };
  const awn = S.awnings = new THREE.Group(); street.add(awn); S.chimneys = [];
  let tI = 0;
  const building = (side, zc, w, o = {}) => {
    const g = new THREE.Group(); if (o.end) g.position.set(zc, 0, o.end); else { g.position.set(side * WALL, 0, zc); g.rotation.y = side > 0 ? -Math.PI / 2 : Math.PI / 2; } street.add(g); g.updateMatrixWorld(true);
    const k = o.k ?? Math.floor(r() * 10), fl = FL[k], fh = 3.05 + r() * 0.35, H = 4.19 + fl * fh, f = FAC[k], tr = trim(f.trim), sd = sideM[KIND[k]];
    noClip(at(mesh(new THREE.BoxGeometry(w - 0.012, H - 4.19, 9), [sd, sd, sd, sd, facM[k], sd]), 0, (H + 4.19) / 2, -4.5, g));
    // mouldings: a band at each floor, sills, a cornice, a parapet
    for (let i = 1; i < fl; i++) put(g, tr, box(w - 0.03, 0.13, 0.14), 0, 4.19 + i * fh, 0.06); for (let i = 0; i < fl; i++) for (let c = 0; c < COLS[k]; c++) put(g, tr, box(w / COLS[k] * 0.56, 0.09, 0.2), (c + 0.5) * w / COLS[k] - w / 2, 4.19 + i * fh + fh * (i === 0 ? 0.13 : 0.18), 0.09);
    put(g, tr, box(w - 0.02, 0.2, 0.62), 0, H - 0.18, 0.2); put(g, tr, box(w - 0.04, 0.16, 0.42), 0, H - 0.36, 0.14); put(g, tr, box(w - 0.05, 0.7, 0.3), 0, H + 0.35 - 0.07, -0.08);
    put(g, slate, box(w - 0.1, 1.9, 7.6), 0, H + 0.9, -4.4); if (r() < 0.6) for (let c = 0; c < 2; c++) { const x = (c - 0.5) * w * 0.48; put(g, tr, box(1.1, 1.3, 0.5), x, H + 1.0, -0.55); put(g, sm('#2e363c', 0.3), box(0.74, 0.9, 0.02), x, H + 1.05, -0.285); put(g, slate, box(1.3, 0.12, 0.8), x, H + 1.71, -0.5); }
    for (const [cx, cz] of [[w / 2 - 0.5, -2.2], [-w / 2 + 0.5, -6.2]]) { const ch = 1.6 + r() * 1.0; put(g, stackM, box(0.8, ch + 1.0, 1.7), cx, H + 1.85 + ch / 2 - 0.5, cz); for (let i = 0; i < 4; i++) put(g, pot, cyl(0.11, 0.14, 0.5, 8), cx, H + 1.85 + ch + 0.25, cz - 0.6 + i * 0.4); S.chimneys.push(g.localToWorld(V(cx, H + 2.4 + ch, cz))); }
    // the shop
    const [bg, fg] = o.col || SHOPCOL[Math.floor(r() * SHOPCOL.length)], pm = trim(bg), name = o.name || TRADES[(tI++) % TRADES.length], no = o.no || String(side < 0 ? 165 + Math.round((zc - Z165) / 7.4) : 20 - Math.round(zc / 7.4));
    for (const s of [-1, 1]) { at(mesh(box(0.4, 3.2, 0.3), pm), s * (w / 2 - 0.22), PAVE + 1.6, 0.0, g); put(g, pm, box(0.48, 0.24, 0.42), s * (w / 2 - 0.25), 3.21, 0.02); at(mesh(box(0.46, 0.3, 0.38), pm), s * (w / 2 - 0.24), PAVE + 0.15, 0.03, g); put(g, partyM, box(0.16, 4.0, 2.7), s * (w / 2 - 0.085), 2.15, -1.52); }
    const fas = noClip(mesh(new THREE.BoxGeometry(w - 0.02, 0.68, 0.36), [pm, pm, pm, pm, tm(fasciaTex(name, no, bg, fg, w), 0.55), pm])); at(fas, 0, 3.67, 0.03, g);
    put(g, tr, box(w - 0.015, 0.17, 0.6), 0, 4.1, 0.1);
    const bw = at(mesh(new THREE.PlaneGeometry(w - 0.35, 3.8), shelfM[Math.floor(r() * 4)], { cast: false }), 0, 2.1, -2.6, g); noClip(bw); const fp = new THREE.PlaneGeometry(w - 0.34, 2.8); fp.rotateX(-Math.PI / 2); put(g, floorM, fp, 0, PAVE + 0.02, -1.35);
    const x0 = -w / 2 + 0.42, x1 = w / 2 - 0.42, dw = 1.15, doorL = o.doorL ?? r() < 0.5, dc = doorL ? x0 + dw / 2 : x1 - dw / 2, a = doorL ? x0 + dw + 0.08 : x0, b = doorL ? x1 : x1 - dw - 0.08, bwid = b - a, bc = (a + b) / 2;
    at(mesh(box(0.08, 3.2, 0.62), pm), doorL ? x0 + dw + 0.04 : x1 - dw - 0.04, PAVE + 1.6, -0.2, g);
    at(mesh(box(bwid, 0.6, 0.18), pm), bc, PAVE + 0.3, 0.03, g); put(g, trim(shade(bg, 0.07)), box(bwid * 0.94, 0.36, 0.02), bc, PAVE + 0.31, 0.126); at(mesh(box(bwid + 0.02, 0.05, 0.27), tr), bc, PAVE + 0.625, 0.035, g);
    // the display inside the window
    const goods = new THREE.Group(); g.add(goods); at(mesh(box(bwid - 0.04, 0.62, 0.8), sm('#6a4c34', 0.8)), bc, PAVE + 0.33, -0.5, goods);
    const pal = ['#c8a040', '#8a2a2a', '#e8dcc4', '#2a4a5a', '#5a3a6a', '#3a5a3a', '#d8b48a', '#1c1a1e']; for (let i = 0, n = Math.round(bwid / 0.45); i < n; i++) { const x = a + 0.3 + (bwid - 0.6) * i / Math.max(1, n - 1), c = sm(pal[Math.floor(r() * 8)], 0.6), v = r(), y = PAVE + 0.64, z = -0.36 - r() * 0.3; const G = v < 0.35 ? cyl(0.1, 0.13, 0.28, 12) : v < 0.6 ? box(0.24, 0.42, 0.06) : v < 0.8 ? cyl(0.08, 0.05, 0.5, 10) : box(0.26, 0.2, 0.2); G.computeBoundingBox(); at(mesh(G, c), x, y - G.boundingBox.min.y, z, goods); }
    // glazing: panes, slim mullions and a transom
    const glaz = new THREE.Group(); g.add(glaz); const gy0 = PAVE + 0.65, gy1 = 3.33; at(mesh(box(bwid, gy1 - gy0, 0.014), glassD, { cast: false }), bc, (gy0 + gy1) / 2, 0.02, glaz); const nm = Math.max(2, Math.round(bwid / 1.35)); for (let i = 1; i < nm; i++) at(mesh(box(0.05, gy1 - gy0, 0.07), pm), a + bwid * i / nm, (gy0 + gy1) / 2, 0.02, glaz); at(mesh(box(bwid, 0.06, 0.08), pm), bc, 2.72, 0.02, glaz);
    // the recessed door
    const wood = trim(shade(bg, -0.03)); at(mesh(box(dw, 0.13, 0.75), sm('#b0a898', 0.9)), dc, PAVE + 0.06, -0.31, g); for (const s of [-1, 1]) put(g, wood, box(0.1, 2.2, 0.06), dc + s * (dw / 2 - 0.07), 1.36, -0.5); put(g, wood, box(dw, 0.86, 0.06), dc, 0.69, -0.5 - 0.007); put(g, wood, box(dw, 0.1, 0.06), dc, 2.45, -0.5 + 0.007); put(g, glassD, box(dw - 0.02, 2.2, 0.012), dc, 2.2, -0.52); put(g, BRASSM, new THREE.SphereGeometry(0.035, 8, 6), dc + (doorL ? 0.4 : -0.4), 1.2, -0.44);
    // a striped sun-blind by day
    if (!o.noBlind && r() < 0.62) { const c = BLINDS[Math.floor(r() * 4)]; const bt = tm(tex(canvas(256, 32, (q, W, H) => { for (let i = 0; i < 16; i++) { q.fillStyle = c[i % 2]; q.fillRect(i * 16, 0, 16, H); } }), 1, 1), 0.9, { side: THREE.DoubleSide }); const h = at(new THREE.Group(), bc, 3.3, 0.23, g); const pl = new THREE.PlaneGeometry(bwid, 1.55); pl.translate(0, -0.775, 0); const m = noClip(mesh(pl, bt)); m.rotation.x = -1.2; h.add(m); const vl = new THREE.PlaneGeometry(bwid, 0.2); const v = noClip(mesh(vl, bt)); v.position.set(0, -1.55 * Math.cos(1.2) - 0.1, 1.55 * Math.sin(1.2)); h.add(v); g.updateMatrixWorld(true); awn.attach(h); }
    else if (!o.noBlind && r() < 0.5) { const sx = w / 2 - 0.5; put(g, ironM, box(0.03, 0.03, 0.95), sx, 5.0, 0.48); const col = ['#7a1e1e', '#1a2a4a', '#17352a'][Math.floor(r() * 3)]; put(g, trim(col), cyl(0.36, 0.36, 0.05, 20).rotateZ(Math.PI / 2), sx, 4.6, 0.6); put(g, GOLD, cyl(0.24, 0.24, 0.07, 20).rotateZ(Math.PI / 2), sx, 4.6, 0.6); }
    return { g, glaz, goods, a, b, bc, bwid, gy0, gy1 };
  };
  // the row on each side
  const row = (side, z, zEnd, first) => { while (z < zEnd) { const w = 6.4 + r() * 2.2; building(side, z + w / 2, w); z += w; } };
  const w165 = 7.6; const d = building(-1, Z165, w165, { k: 4, name: 'FINE ART', no: '165', col: ['#17352a', '#e8c868'], doorL: true, noBlind: true }); S.shop165 = d;
  row(-1, Z165 + w165 / 2, 48); { let z = Z165 - w165 / 2; while (z > -116) { const w = 6.4 + r() * 2.2; building(-1, z - w / 2, w); z -= w; } } row(1, -117, 48);
  for (let x = -27; x < 27;) { const w = 6.6 + r() * 1.6; building(1, x + w / 2, w, { end: -131, noBlind: true, no: String(Math.round(x / 7) + 60) }); x += w; }   // the far side of the cross street
  // the smashed window of No. 165: jagged teeth left in the frame, glass on the sill and pavement
  { const B = S.broken = new THREE.Group(); d.g.add(B); const gm = new THREE.MeshStandardMaterial({ color: '#c8dce2', roughness: 0.08, metalness: 0.2, transparent: true, opacity: 0.5, side: THREE.DoubleSide, depthWrite: false }), q = rng(165); const sh = [];
    const tri = (p, c, n) => { const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute([...p, ...c, ...n], 3)); G.computeVertexNormals(); return G; };
    for (let i = 0, n = 17; i < n; i++) { const x = d.a + d.bwid * i / n, w = d.bwid / n; sh.push(tri([x, d.gy1, 0.02], [x + w, d.gy1, 0.02], [x + w * q(), d.gy1 - 0.12 - q() * 0.55, 0.02])); if (i < 4 || i > 13) sh.push(tri([x, d.gy0, 0.02], [x + w * q(), d.gy0 + 0.1 + q() * 0.5, 0.02], [x + w, d.gy0, 0.02])); }
    for (const [x, s] of [[d.a, 1], [d.b, -1]]) for (let i = 0; i < 9; i++) { const y = d.gy0 + (d.gy1 - d.gy0) * i / 9, h = (d.gy1 - d.gy0) / 9; sh.push(tri([x, y, 0.024], [x + s * (0.15 + q() * 0.45), y + h * q(), 0.024], [x, y + h, 0.024])); }
    B.add(noClip(mesh(mergeGeometries(sh), gm, { cast: false }))); B.visible = false; }
  // ---- gas lamps ----
  const post = new THREE.LatheGeometry([[0.13, 0], [0.13, 0.28], [0.09, 0.34], [0.075, 0.9], [0.055, 1.0], [0.045, 3.0], [0.07, 3.06], [0.07, 3.12], [0.03, 3.2]].map(p => new THREE.Vector2(...p)), 12);
  S.lampGlass = new THREE.MeshStandardMaterial({ color: '#f4ecd4', roughness: 0.3, emissive: '#ffd48a', emissiveIntensity: 0 });
  const lampAt = (x, z) => { LAMPS.push([x, z]); const g = at(new THREE.Group(), x, PAVE + 0.001, z, street); at(mesh(post, ironM), 0, 0, 0, g); noClip(at(mesh(box(0.7, 0.03, 0.03), ironM), 0, 2.86, 0, g)); const c = new THREE.CylinderGeometry(0.2, 0.12, 0.42, 4); c.rotateY(Math.PI / 4); at(mesh(c, S.lampGlass, { cast: false }), 0, 3.42, 0, g);
    const cap = new THREE.ConeGeometry(0.24, 0.2, 4); cap.rotateY(Math.PI / 4); at(mesh(cap, ironM), 0, 3.735, 0, g); at(mesh(cyl(0.02, 0.03, 0.1, 8), ironM), 0, 3.87, 0, g); };
  for (let i = -8; i <= 2; i++) lampAt(-4.95, -7.5 + i * 18); for (let i = -7; i <= 2; i++) lampAt(4.95, 1.5 + i * 18);
  { const B = S.barrow = at(new THREE.Group(), 3.84, 0, -4.2, street), gr = sm('#3f6a4a', 0.7), wd = sm('#7a5434', 0.85); at(mesh(box(0.74, 0.08, 1.5), wd), 0, 0.78, 0, B); for (const s of [-1, 1]) { at(mesh(box(0.04, 0.2, 1.5), gr), s * 0.395, 0.86, 0, B); at(mesh(box(0.04, 0.04, 0.7), wd), s * 0.3, 0.72, 1.05, B); at(mesh(box(0.05, 0.735, 0.05), wd), s * 0.28, 0.3725, 0.62, B); const ty = new THREE.TorusGeometry(0.36, 0.03, 6, 26); ty.rotateY(Math.PI / 2); at(mesh(ty, ironM), s * 0.46, 0.39, -0.25, B); for (let i = 0; i < 5; i++) { const sp = noClip(at(mesh(box(0.02, 0.68, 0.03), wd), s * 0.46, 0.39, -0.25, B)); sp.rotation.x = i * Math.PI / 5; } } { const ax = cyl(0.025, 0.025, 0.96, 6); ax.rotateZ(Math.PI / 2); at(mesh(ax, ironM), 0, 0.39, -0.25, B); at(mesh(box(0.5, 0.33, 0.1), wd), 0, 0.57, -0.25, B); }
    const fl = ['#d8405a', '#f0c040', '#f4f0e4', '#c060a8', '#e87a3a', '#7a6ad0'], q = rng(9); for (let i = 0; i < 12; i++) { const x = -0.24 + (i % 3) * 0.24, z = -0.56 + Math.floor(i / 3) * 0.37, c = fl[Math.floor(q() * 6)], gs = [], ls = []; at(mesh(cyl(0.085, 0.07, 0.16, 10), sm('#a8623c', 0.85)), x, 0.901, z, B); for (let k = 0; k < 9; k++) { const s = new THREE.SphereGeometry(0.042, 6, 5); s.translate((q() - 0.5) * 0.17, 1.1 + q() * 0.13, (q() - 0.5) * 0.2); gs.push(s); const l = new THREE.SphereGeometry(0.05, 5, 4); l.translate((q() - 0.5) * 0.14, 1.03 + q() * 0.05, (q() - 0.5) * 0.18); ls.push(l); } B.add(noClip(at(mesh(mergeGeometries(ls), sm('#4a7a3a', 0.9)), x, 0, z))); B.add(noClip(at(mesh(mergeGeometries(gs), sm(c, 0.8)), x, 0, z))); } }
  // ---- the merged mouldings, roofs and trims ----
  for (const [m, gs] of bag) { const M = noClip(mesh(mergeGeometries(gs), m)); if (m === glassD) M.castShadow = false; street.add(M); }
  // ---- the city beyond: a cross street closing the view, then roofs, chimneys and spires as far as the haze ----
  { const bodies = [], roofs = [], stacks = [], q = rng(77); const add = (x, z, w, d2, h) => { bodies.push([M4(x, h / 2, z, 0, w, h, d2), ['#8a7a60', '#7a4a3c', '#b0a68e', '#8c867c', '#9c8a68'][Math.floor(q() * 5)]]); roofs.push(M4(x, h + 0.7, z, 0, w * 0.94, 1.4, d2 * 0.9)); for (let i = 0; i < 2; i++) stacks.push(M4(x + (q() - 0.5) * w * 0.8, h + 2.2, z + (q() - 0.5) * d2 * 0.8, 0, 0.9, 3, 1.4)); };
    for (let z = -330; z < 200; z += 13) for (let x = 26; x < 230; x += 14) for (const s of [-1, 1]) add(s * (x + q() * 3), z + q() * 3, 10 + q() * 3, 10 + q() * 2, 11 + q() * 8);
    for (let z = -330; z < -146; z += 13) for (let x = -19; x < 20; x += 12.5) add(x + q(), z, 11, 10 + q() * 2, 12 + q() * 7);
    const bm = new THREE.InstancedMesh(box(1, 1, 1), sm('#ffffff', 0.95), bodies.length); bodies.forEach(([m, c], i) => { bm.setMatrixAt(i, m); bm.setColorAt(i, new THREE.Color(c)); }); const inst = (list, m, geo) => { const I = new THREE.InstancedMesh(geo, m, list.length); list.forEach((x, i) => I.setMatrixAt(i, x)); I.receiveShadow = true; I.computeBoundingSphere(); street.add(I); return I; };
    bm.receiveShadow = true; bm.computeBoundingSphere(); street.add(bm); inst(roofs, slate, box(1, 1, 1)); inst(stacks, stackM, box(1, 1, 1));
    for (const [x, z, h] of [[-38, -160, 46], [62, -210, 54], [-96, -120, 40], [30, -290, 60]]) { noClip(at(mesh(box(6, h * 0.62, 6), sideM.stone), x, h * 0.31, z, street)); noClip(at(mesh(new THREE.ConeGeometry(3.6, h * 0.42, 8), slate), x, h * 0.62 + h * 0.21, z, street)); } }
}
const BRASSM = sm('#c9a24a', 0.3, { metal: 0.8 }), GOLD = sm('#e0b84a', 0.4, { metal: 0.5 }), ironM = sm('#20221f', 0.45, { metal: 0.4 });

// ================= the police court =================
export const CT = { dais: 0.9, desk: 2.0, dockF: 0.32, dock: V(0, 0.32, 1.3), mag: V(0, 0.9, -4.35), wit: V(-3.35, 0.32, -0.9), clerk: V(0, 0, -2.75), gaol: V(1.75, 0, 1.45) };
function buildCourt(root) {
  const c = S.court = at(new THREE.Group(), COURT.x, COURT.y, COURT.z, root); const r = rng(20);
  const oak = sm('#5a3820', 0.55), oakD = sm('#42281a', 0.6), oakL = sm('#74492a', 0.55), wallM = sm('#9aa48c', 0.95), top = sm('#4a2a1a', 0.45), leather = sm('#1f3a2c', 0.55), paper = sm('#efe6d0', 0.9);
  const boards = tex(canvas(512, 512, (g, w, h) => { for (let y = 0; y < h; y += 32) { const v = r(); g.fillStyle = `rgb(${112 + v * 26},${80 + v * 20},${52 + v * 14})`; g.fillRect(0, y, w, 31); g.fillStyle = 'rgba(20,10,5,0.55)'; g.fillRect(0, y + 31, w, 1.5); } }), 4, 4);
  const fl = new THREE.PlaneGeometry(15, 13); fl.rotateX(-Math.PI / 2); at(mesh(fl, tm(boards, 0.7), { cast: false }), 0, 0, 0, c);
  const wall = (w, h, x, y, z, ry) => { const m = at(noClip(mesh(new THREE.PlaneGeometry(w, h), wallM, { cast: false })), x, y, z, c); m.rotation.y = ry; return m; };
  wall(15, 7, 0, 3.5, -5.4, 0); wall(15, 7, 0, 3.5, 6.4, Math.PI); wall(12, 7, -7.4, 3.5, 0.5, Math.PI / 2); wall(12, 7, 7.4, 3.5, 0.5, -Math.PI / 2); { const p = new THREE.PlaneGeometry(15, 13); p.rotateX(Math.PI / 2); noClip(at(mesh(p, sm('#d0c8b0', 0.95), { cast: false }), 0, 7, 0, c)); }
  // a panelled dado round the room
  const dado = (len, x, z, ry) => { const g = at(new THREE.Group(), x, 0, z, c); g.rotation.y = ry; at(mesh(box(len, 2.3, 0.08), oak), 0, 1.15, 0.04, g); at(mesh(box(len, 0.1, 0.16), oakL), 0, 2.35, 0.08, g); at(mesh(box(len, 0.22, 0.13), oakD), 0, 0.11, 0.065, g); for (let i = 0, n = Math.round(len / 1.0); i < n; i++) at(mesh(box(0.7, 1.6, 0.03), oakD), -len / 2 + (i + 0.5) * len / n, 1.25, 0.095, g); };
  dado(14.8, 0, -5.4, 0); dado(14.8, 0, 6.4, Math.PI); dado(11.4, -7.4, 0.5, Math.PI / 2); dado(11.4, 7.4, 0.5, -Math.PI / 2);
  // tall windows on the right-hand wall (daylight) and a pair behind the public
  S.courtWin = new THREE.MeshStandardMaterial({ color: '#dfe8ee', emissive: '#e8f0f4', emissiveIntensity: 1.1, roughness: 0.4 });
  const win = (x, z, ry) => { const g = at(new THREE.Group(), x, 0, z, c); g.rotation.y = ry; noClip(at(mesh(box(1.5, 3.2, 0.02), S.courtWin, { cast: false }), 0, 4.4, 0.02, g)); for (const s of [-1, 0, 1]) noClip(at(mesh(box(s ? 0.12 : 0.05, 3.3, 0.1), oakL), s * 0.76, 4.4, 0.06, g)); for (const y of [2.76, 3.8, 4.9, 6.04]) noClip(at(mesh(box(1.66, y > 3 && y < 6 ? 0.05 : 0.12, 0.12), oakL), 0, y, 0.066, g)); };
  for (const z of [-3, 0.4, 3.8]) { win(7.4, z, -Math.PI / 2); win(-7.4, z, Math.PI / 2); }
  // the bench: a dais, a long desk, the magistrate's chair, the royal arms above
  at(mesh(box(8, 0.9, 2.3), oakD), 0, 0.45, -4.16, c); at(mesh(box(6.4, 1.06, 0.1), oak), 0, 1.43, -3.36, c); for (let i = 0; i < 6; i++) at(mesh(box(0.8, 0.74, 0.03), oakL), -2.65 + i * 1.06, 1.42, -3.295, c); at(mesh(box(6.6, 0.07, 0.72), top), 0, 1.995, -3.56, c); at(mesh(box(6.5, 0.1, 0.05), oakL), 0, 1.9, -3.285, c);
  { const g = at(new THREE.Group(), 0, 0.9, -4.72, c); at(mesh(rbox(0.8, 0.1, 0.46, 0.03), leather), 0, 0.51, 0.13, g); at(mesh(box(0.7, 0.44, 0.38), oakD), 0, 0.235, 0.13, g); at(mesh(rbox(0.86, 1.6, 0.1, 0.03), oak), 0, 1.25, -0.17, g); at(mesh(rbox(0.66, 1.0, 0.05, 0.02), leather), 0, 1.22, -0.1, g); at(mesh(new THREE.ConeGeometry(0.44, 0.22, 4).rotateY(Math.PI / 4).scale(1, 1, 0.2), oak), 0, 2.16, -0.17, g); }
  { const arms = canvas(512, 512, (g, w, h) => { g.fillStyle = '#3a2416'; g.fillRect(0, 0, w, h); g.strokeStyle = '#c9a24a'; g.lineWidth = 14; g.strokeRect(12, 12, w - 24, h - 24); const P = new Path2D('M126 130 H386 V300 Q386 400 256 450 Q126 400 126 300 Z'); g.save(); g.clip(P); g.fillStyle = '#b02a22'; g.fillRect(0, 0, 256, 280); g.fillRect(256, 280, 256, 260); g.fillStyle = '#e0b84a'; g.fillRect(256, 0, 256, 280); g.fillStyle = '#23448a'; g.fillRect(0, 280, 256, 260); g.strokeStyle = '#e0b84a'; g.lineWidth = 12; for (const y of [170, 205, 240]) { g.beginPath(); g.moveTo(150, y); g.lineTo(232, y); g.stroke(); } for (const y of [320, 355, 390]) { g.beginPath(); g.moveTo(276, y); g.lineTo(350, y); g.stroke(); } g.strokeStyle = '#b02a22'; g.strokeRect(282, 156, 84, 96); g.strokeStyle = '#e0b84a'; g.lineWidth = 9; g.beginPath(); g.moveTo(232, 318); g.quadraticCurveTo(196, 300, 170, 316); g.quadraticCurveTo(160, 360, 206, 408); g.lineTo(232, 318); g.stroke(); g.lineWidth = 3; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(184 + i * 11, 316); g.lineTo(184 + i * 11, 384 - i * 6); g.stroke(); } g.restore(); g.strokeStyle = '#e8c868'; g.lineWidth = 10; g.stroke(P); g.fillStyle = '#e8c868'; g.fillRect(186, 96, 140, 22); for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(190 + i * 28, 98); g.lineTo(204 + i * 28, 56); g.lineTo(218 + i * 28, 98); g.fill(); } }); noClip(at(mesh(new THREE.BoxGeometry(1.5, 1.5, 0.08), [oakD, oakD, oakD, oakD, tm(tex(arms), 0.6), oakD]), 0, 4.5, -5.35, c)); }
  // papers, inkwell and a pen stand on the bench; the clerk's table below
  const ink = (x, y, z) => { at(mesh(cyl(0.04, 0.05, 0.07, 10), sm('#1a2030', 0.3)), x, y + 0.035, z, c); const p = at(mesh(box(0.012, 0.26, 0.05), paper), x + 0.01, y + 0.2, z, c); p.rotation.z = -0.35; };
  at(mesh(box(0.42, 0.014, 0.3), paper), 0.1, 2.0385, -3.6, c); at(mesh(box(0.34, 0.07, 0.24), sm('#5a1c1c', 0.6)), -0.85, 2.066, -3.55, c); at(mesh(box(0.3, 0.06, 0.22), sm('#1c2c4a', 0.6)), -0.85, 2.132, -3.55, c); ink(0.55, 2.03, -3.45);
  at(mesh(box(2.6, 0.06, 0.8), top), -1.9, 0.77, -2.1, c); at(mesh(box(2.4, 0.7, 0.06), oak), -1.9, 0.385, -1.78, c); for (const s of [-1, 1]) at(mesh(box(0.06, 0.7, 0.6), oak), s * 1.17 - 1.9, 0.385, -2.12, c); at(mesh(box(0.4, 0.014, 0.28), paper), -1.9, 0.8085, -2.16, c); at(mesh(box(0.36, 0.09, 0.26), sm('#3a2618', 0.7)), -1.1, 0.846, -2.1, c); ink(-2.4, 0.8, -2.0); at(mesh(box(0.6, 0.45, 0.32), oakD), -1.9, 0.226, -2.79, c);
  // the dock: a raised, railed pen facing the bench; and the witness box
  const pen = (x, z, w, d, ry, H) => { const g = at(new THREE.Group(), x, 0, z, c); g.rotation.y = ry; at(mesh(box(w, 0.32, d), oakD), 0, 0.161, 0, g); for (const s of [-1, 1]) { at(mesh(box(0.06, H, d), oak), s * (w / 2 - 0.03), 0.321 + H / 2, 0, g); at(mesh(box(0.012, H - 0.3, d - 0.3), oakL), s * (w / 2 + 0.006), 0.321 + H / 2, 0, g); } at(mesh(box(w - 0.12, H, 0.06), oak), 0, 0.321 + H / 2, -d / 2 + 0.03, g); for (let i = 0, n = 3; i < n; i++) at(mesh(box((w - 0.4) / n - 0.05, H - 0.3, 0.016), oakL), -w / 2 + 0.2 + (i + 0.5) * (w - 0.4) / n, 0.321 + H / 2, -d / 2 - 0.007, g);
    at(mesh(box(w + 0.08, 0.05, 0.12), oakL), 0, 0.346 + H, -d / 2 + 0.03, g); for (const s of [-1, 1]) at(mesh(box(0.12, 0.05, d - 0.1), oakL), s * (w / 2 - 0.03), 0.346 + H, 0.06, g); return g; };
  const dk = pen(0, 1.3, 2.0, 1.3, 0, 0.72); for (let i = 0; i < 9; i++) { noClip(at(mesh(cyl(0.012, 0.012, 0.2, 6), BRASSM), -0.92 + i * 0.23, 1.19, -0.62, dk)); } noClip(at(mesh(cyl(0.02, 0.02, 1.96, 8).rotateZ(Math.PI / 2), BRASSM), 0, 1.3, -0.62, dk));
  pen(-3.35, -0.9, 1.3, 1.2, -Math.PI / 2, 0.72);
  // public benches at the back
  for (const [z, x] of [[3.5, 0], [4.8, 0]]) { at(mesh(box(8.4, 0.06, 0.36), oakL), x, 0.45, z + 0.015, c); at(mesh(box(8.4, 0.5, 0.06), oak), x, 0.78, z + 0.27, c); for (const s of [-1, -0.33, 0.33, 1]) at(mesh(box(0.06, 0.41, 0.32), oakD), x + s * 4.0, 0.21, z + 0.015, c); }
  // gas pendants and a wall clock
  for (const [x, z] of [[-2.6, 0.4], [2.6, 0.4]]) { noClip(at(mesh(cyl(0.015, 0.015, 2.4, 6), BRASSM), x, 5.8, z, c)); noClip(at(mesh(cyl(0.3, 0.12, 0.16, 14), sm('#f4e8c8', 0.4, { emissive: '#ffd890', ei: 0.9 })), x, 4.55, z, c)); }
  c.visible = false;
}
export function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); buildStreet(S.root); buildCourt(S.root); }

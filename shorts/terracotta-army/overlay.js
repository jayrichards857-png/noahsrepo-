// On-screen graphics, after the reference POV style: small caps over a big date at the top, a stat block top-left,
// a serif title with one red phrase, italic captions with red keywords, and a few labels pinned to the scene.
// Pure function of t. overlayEvents() lists the moments that get a sound.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const fmt = n => Math.round(n).toLocaleString('en-US');
const win = (t, a, b, fi = 0.35, fo = 0.35) => ease(range(t, a, a + fi)) * (1 - ease(range(t, b - fo, b)));

// ---- schedules ----
export const TITLE = [0.25, 3.55];
const HEADER = [ // [t0, t1, small caps line, year spec]  year: number, or ['roll', from, to, a, b]
  [0.2, 7.45, 'March · Xiyang village, Shaanxi', 1974],
  [7.45, 18.0, 'March · Xiyang village, Shaanxi', 1974],
  [18.1, 29.2, 'Pit 1 · Lintong, near Xi\'an', 1974],
  [29.2, 32.2, 'The Qin dynasty', ['roll', 1974, -210, 29.3, 30.95]],
  [32.2, 36.0, 'The first emperor\'s tomb', -210],
  [36.0, 39.75, 'Underground', ['roll', -210, 1974, 36.15, 39.4]],
  [39.75, 41.45, 'March · Xiyang village, Shaanxi', 1974],
];
const COUNTERS = [
  { t0: 7.62, t1: 11.9, label: 'Pieces found', sub: 'of one clay soldier', steps: [[7.7, '1'], [8.1, '2'], [8.5, '3'], [8.9, '4'], [9.25, '5']] },
  { t0: 20.5, t1: 25.35, label: 'Figures in the pits', sub: 'an estimate, across three pits', count: [0, 8000, 20.6, 22.3], suffix: '+' },
  { t0: 36.2, t1: 39.7, label: 'Years underground', sub: 'from about 210 BC to 1974', count: [0, 2000, 36.35, 39.3], suffix: '+' },
];
const CHIPS = [[26.35, 29.1, 'Made from moulds, then finished by hand'], [30.45, 32.15, 'Every figure was once brightly painted']];
const CARD = [33.95, 35.95], SEAL = 34.45;
const SCALE = [10.15, 11.9], PITL = [23.15, 25.4], FLASH = 40.36, END = [41.7, 44.6];
const MAPS = [['mapB', 'army', 32.45, 34.1, 150], ['mapA', 'mound', 34.45, 36.0, 120]]; // [element, scene anchor, t0, t1, pin length]

let CAPS = [];
export function setCaptions(c) { CAPS = c; }
const yearHTML = y => y < 0 ? `${-y}<span class="bc">BC</span>` : (y < 1000 ? `${Math.max(1, y)}<span class="bc">AD</span>` : `${y}`);
function yearAt(spec, t) {
  if (typeof spec === 'number') return spec;
  const [, a, b, t0, t1] = spec; const k = ease(range(t, t0, t1)); let y = Math.round(a + (b - a) * k); if (y === 0) y = b > a ? 1 : -1; return y;
}

const capEls = [];
export function initOverlay() {
  const gc = $('grain'), gg = gc.getContext('2d');
  const tiles = Array.from({ length: 6 }, (_, k) => { const im = gg.createImageData(270, 480); let s = 99 + k * 7919; for (let i = 0; i < im.data.length; i += 4) { s = (s * 16807) % 2147483647; const v = (s / 2147483647) * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } return im; });
  initOverlay.grain = f => gg.putImageData(tiles[f % tiles.length], 0, 0);
  // caption spans
  const cap = $('cap');
  CAPS.forEach((c, i) => { const d = document.createElement('div'); d.style.display = 'none'; d.innerHTML = c.words.map(w => `<span class="w${w.k ? ' k' : ''}">${w.w}</span>`).join(' '); cap.appendChild(d); capEls.push(d); });
}

// labels pinned to the scene follow points projected from the 3D camera each frame (pins)
const POS = { pit: { x: 60, y: 1500 } };

export function updateOverlay(t, pins = {}) {
  initOverlay.grain && initOverlay.grain(Math.round(t * 30));
  // header
  const H = HEADER.find(h => t >= h[0] && t < h[1]);
  const hdr = $('hdr');
  const hOp = H ? Math.min(range(t, 0.2, 0.55), 1 - range(t, 41.25, 41.45)) : 0;
  hdr.style.opacity = hOp;
  if (H) { $('hdrA').textContent = H[2]; $('hdrB').innerHTML = yearHTML(yearAt(H[3], t)); }
  // title
  const ti = $('title'); const tk = win(t, TITLE[0], TITLE[1], 0.4, 0.4); ti.style.opacity = tk; ti.style.transform = `translateY(${(1 - easeOut(range(t, TITLE[0], TITLE[0] + 0.6))) * 24}px)`;
  // counter
  const C = COUNTERS.find(c => t >= c.t0 && t < c.t1); const ctr = $('ctr');
  if (C) { const op = win(t, C.t0, C.t1, 0.3, 0.3); ctr.style.opacity = op; $('ctrL').textContent = C.label; $('ctrS').textContent = C.sub;
    let v; if (C.steps) { const s = C.steps.filter(s => t >= s[0]); v = s.length ? s[s.length - 1][1] : '0'; const last = s.length ? s[s.length - 1][0] : -9; $('ctrN').style.transform = `scale(${1 + 0.12 * Math.max(0, 1 - (t - last) / 0.25)})`; }
    else { const [a, b, t0, t1] = C.count; const k = easeOut(range(t, t0, t1)); v = fmt(a + (b - a) * k) + (k >= 1 ? C.suffix : ''); $('ctrN').style.transform = ''; }
    $('ctrN').textContent = v; $('ctrR').style.transform = `scaleX(${easeOut(range(t, C.t0, C.t0 + 0.6))})`; }
  else ctr.style.opacity = 0;
  // captions: words appear as they are spoken
  const ci = CAPS.findIndex(c => t >= c.s && t < c.e);
  capEls.forEach((d, i) => { d.style.display = i === ci ? 'block' : 'none'; });
  if (ci >= 0) { const c = CAPS[ci]; const ws = capEls[ci].children; const fade = 1 - range(t, c.e - 0.12, c.e);
    c.words.forEach((w, j) => { const k = easeOut(range(t, w.s - 0.08, w.s + 0.1)); ws[j].style.opacity = k * fade; ws[j].style.transform = `translateY(${(1 - k) * 10}px)`; }); }
  $('cap').style.opacity = t > END[0] - 0.1 ? 0 : 1;
  // fact chip
  const ch = CHIPS.find(c => t >= c[0] && t < c[1]); const chip = $('chip');
  if (ch) { chip.innerHTML = `<b>—</b>${ch[2]}`; chip.style.opacity = win(t, ch[0], ch[1], 0.35, 0.35); chip.style.transform = `translateY(${(1 - easeOut(range(t, ch[0], ch[0] + 0.5))) * 14}px)`; } else chip.style.opacity = 0;
  // emperor card + seal
  const cd = $('card'); cd.style.opacity = win(t, CARD[0], CARD[1], 0.4, 0.35); cd.style.transform = `translateY(${(1 - easeOut(range(t, CARD[0], CARD[0] + 0.6))) * 20}px)`;
  const sk = range(t, SEAL, SEAL + 0.18); $('seal').style.opacity = sk > 0 ? 1 : 0; $('seal').style.transform = `scale(${sk > 0 ? 1 + 0.6 * (1 - easeOut(sk)) : 1}) rotate(-6deg)`;
  // scale bar (life-size)
  { const B = pins.gB, T = pins.gT, X = pins.gX, k = easeOut(range(t, SCALE[0], SCALE[0] + 0.6)), op = B && T && X ? win(t, SCALE[0], SCALE[1], 0.2, 0.3) : 0; const sc = $('scale'); sc.style.opacity = op;
    if (op > 0) { const x = X.x + 30, top = T.y, bot = B.y; const bar = $('scaleBar'); bar.style.left = x + 'px'; bar.style.top = top + 'px'; bar.style.height = (bot - top) + 'px'; bar.style.transform = `scaleY(${k})`;
      const tx = $('scaleT'); tx.style.left = (x - 70) + 'px'; tx.style.top = (top - 150) + 'px'; tx.style.opacity = range(t, SCALE[0] + 0.3, SCALE[0] + 0.6); } }
  // pit label
  { const el = $('pitL'), P = POS.pit; el.style.left = P.x + 'px'; el.style.top = P.y + 'px'; el.style.opacity = win(t, PITL[0], PITL[1], 0.4, 0.3); el.style.transform = `translateY(${(1 - easeOut(range(t, PITL[0], PITL[0] + 0.6))) * 16}px)`; }
  // map pins
  for (const [id, key, t0, t1, len] of MAPS) { const el = $(id), P = pins[key]; const op = P && P.z < 1 ? win(t, t0, t1, 0.3, 0.35) : 0; el.style.opacity = op; if (!op) continue;
    const k = easeOut(range(t, t0, t0 + 0.5)); el.style.left = P.x + 'px'; el.style.top = P.y + 'px'; const pin = el.querySelector('.pin'); pin.style.left = '-1px'; pin.style.top = -(len * k) + 'px'; pin.style.height = (len * k) + 'px';
    const tx = el.querySelector('.tx'); tx.style.position = 'absolute'; tx.style.left = '-200px'; tx.style.width = '400px'; tx.style.textAlign = 'center'; tx.style.top = -(len + 86) + 'px'; tx.style.opacity = range(t, t0 + 0.3, t0 + 0.6); }
  // flash on the strike
  $('flash').style.opacity = 0.55 * Math.max(0, 1 - Math.abs(t - FLASH - 0.03) / 0.16);
  // end card
  const en = $('end'); en.style.opacity = win(t, END[0], END[1] + 1, 0.5, 0.1); en.style.transform = `translateY(${(1 - easeOut(range(t, END[0], END[0] + 0.7))) * 22}px)`;
}

export function overlayEvents() {
  const ev = [];
  ev.push({ t: TITLE[0], kind: 'title' });
  for (const h of HEADER) { if (h[0] > 1 && h[2] !== HEADER[HEADER.indexOf(h) - 1]?.[2]) ev.push({ t: h[0], kind: 'hdr' }); if (Array.isArray(h[3])) ev.push({ t: h[3][3], kind: 'roll', dur: h[3][4] - h[3][3], dir: h[3][2] > h[3][1] ? 1 : -1 }); }
  for (const c of COUNTERS) { ev.push({ t: c.t0, kind: 'ctr' }); if (c.steps) c.steps.forEach(s => ev.push({ t: s[0], kind: 'tick' })); else { const [a, b, t0, t1] = c.count; for (let k = 1; k <= 14; k++) ev.push({ t: t0 + (t1 - t0) * (1 - Math.pow(1 - k / 14, 1 / 3)), kind: 'tick', soft: 1 }); } }
  for (const c of CHIPS) ev.push({ t: c[0], kind: 'chip' });
  ev.push({ t: CARD[0], kind: 'card' }, { t: SEAL, kind: 'seal' }, { t: SCALE[0], kind: 'scale' }, { t: PITL[0], kind: 'chip' }, ...MAPS.map(m => ({ t: m[2], kind: 'pin' })), { t: FLASH, kind: 'flash' }, { t: END[0], kind: 'end' });
  return ev.sort((a, b) => a.t - b.t);
}

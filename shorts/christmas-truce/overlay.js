// On-screen graphics, after the reference POV style: small caps over a big clock at the top, a distance counter top-left,
// a serif title with red words, italic captions with red keywords, fact chips, and an end card over a fade to black.
// Pure function of t. overlayEvents() lists the moments that get a sound.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const win = (t, a, b, fi = 0.35, fo = 0.35) => ease(range(t, a, a + fi)) * (1 - ease(range(t, b - fo, b)));

// ---- schedules ----
export const TITLE = [0.3, 4.85];
// [t0, t1, small caps line, big line]   big line: a string, or ['clock', from minutes, to minutes, a, b]
const HEADER = [
  [5.6, 11.05, 'Western Front · Flanders', 'December 1914'],
  [11.05, 17.6, 'Thursday · 24 December 1914', '15:40'],
  [17.6, 24.4, 'Christmas Eve · 24 December', ['clock', 19 * 60 + 28, 19 * 60 + 41, 17.7, 24.3]],
  [24.4, 28.25, 'Christmas Eve · 24 December', ['clock', 19 * 60 + 44, 19 * 60 + 47, 24.5, 28.1]],
  [28.25, 38.6, 'Christmas Day · 25 December', ['clock', 8 * 60 + 40, 10 * 60 + 5, 28.3, 38.5]],
  [38.6, 44.65, 'Christmas Day · 25 December', ['clock', 13 * 60 + 10, 13 * 60 + 55, 38.7, 44.5]],
  [44.65, 47.65, 'Saturday · 26 December 1914', '07:50'],
];
// metres between the British and the Germans in our scene: 30 across no man's land, 0 when they meet, 30 again the next day
const DIST = [[11.05, 30], [28.6, 30], [32.6, 0], [44.9, 0], [46.6, 30]];
const CTR = [11.35, 47.6];
export const CARD = [-10, -9];
const CHIPS = [[11.7, 14.85, 'Weeks of rain had flooded the trenches with mud'], [18.2, 20.85, 'That night a hard frost turned the ground white'],
  [21.6, 24.3, 'Thousands of small trees were sent to the German troops'], [25.0, 28.15, "Many accounts mention 'Stille Nacht', Silent Night"],
  [29.0, 33.2, 'No one ordered it: the truces were unofficial'], [34.0, 38.5, 'They swapped tobacco, food, buttons and badges'],
  [39.0, 44.4, 'Only a handful of reliable accounts mention football'], [45.2, 47.55, 'In most places the war was back within days'],
  [48.3, 53.4, 'Estimates of how many took part run up to 100,000']];
export const FLASHES = [];
const END = [53.9, 57.0], BLACK = [55.3, 56.3];
const MAPS = [];
let CAPS = [];
export function setCaptions(c) { CAPS = c; }
const pad = n => String(n).padStart(2, '0');
function bigAt(spec, t) {
  if (typeof spec === 'string') return spec;
  const [kind, a, b, t0, t1] = spec; const k = ease(range(t, t0, t1));
  if (kind === 'clock') { const m = Math.round(a + (b - a) * k); return `${pad(Math.floor(m / 60))}:${pad(m % 60)}`; }
  return String(Math.round(a + (b - a) * k));
}
function distAt(t) { let i = 0; while (i < DIST.length - 1 && t >= DIST[i + 1][0]) i++; const [t0, a] = DIST[i], [t1, b] = DIST[Math.min(DIST.length - 1, i + 1)]; if (i === DIST.length - 1 || a === b) return a; return Math.round(a + (b - a) * ease(range(t, t0, t1))); }

const capEls = [];
export function initOverlay() {
  const gc = $('grain'), gg = gc.getContext('2d');
  const tiles = Array.from({ length: 6 }, (_, k) => { const im = gg.createImageData(270, 480); let s = 99 + k * 7919; for (let i = 0; i < im.data.length; i += 4) { s = (s * 16807) % 2147483647; const v = (s / 2147483647) * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } return im; });
  initOverlay.grain = f => gg.putImageData(tiles[f % tiles.length], 0, 0);
  const cap = $('cap');
  CAPS.forEach((c, i) => { const d = document.createElement('div'); d.style.display = 'none'; d.innerHTML = c.words.map(w => `<span class="w${w.k ? ' k' : ''}">${w.w}</span>`).join(' '); cap.appendChild(d); capEls.push(d); });
}

export function updateOverlay(t, pins = {}) {
  initOverlay.grain && initOverlay.grain(Math.round(t * 30));
  // header
  const H = HEADER.find(h => t >= h[0] && t < h[1]); const hdr = $('hdr');
  hdr.style.opacity = H ? range(t, 0.2, 0.55) : 0;
  if (H) { $('hdrA').textContent = H[2]; $('hdrB').textContent = bigAt(H[3], t); }
  // title
  const ti = $('title'); const tk = win(t, TITLE[0], TITLE[1], 0.4, 0.4); ti.style.opacity = tk; ti.style.transform = `translateY(${(1 - easeOut(range(t, TITLE[0], TITLE[0] + 0.6))) * 24}px)`;
  // distance counter
  { const ctr = $('ctr'); ctr.style.opacity = win(t, CTR[0], CTR[1], 0.35, 0.4); const d = distAt(t); $('ctrL').textContent = 'Distance to the enemy'; $('ctrN').innerHTML = `${d}<span class="u">m</span>`;
    $('ctrR').style.transform = `scaleX(${easeOut(range(t, CTR[0], CTR[0] + 0.6)) * (0.15 + 0.85 * d / 30)})`;
    $('ctrS').textContent = t < 28.6 ? "across no man's land" : t < 33.3 ? 'they walked out to meet' : t < 44.9 ? 'for one Christmas' : 'back in the trenches'; }
  // captions: words appear as they are spoken
  const ci = CAPS.findIndex(c => t >= c.s && t < c.e);
  capEls.forEach((d, i) => { d.style.display = i === ci ? 'block' : 'none'; });
  if (ci >= 0) { const c = CAPS[ci]; const ws = capEls[ci].children; const fade = 1 - range(t, c.e - 0.12, c.e);
    c.words.forEach((w, j) => { const k = easeOut(range(t, w.s - 0.08, w.s + 0.1)); ws[j].style.opacity = k * fade; ws[j].style.transform = `translateY(${(1 - k) * 10}px)`; }); }
  $('cap').style.opacity = t > END[0] - 0.1 ? 0 : 1;
  // fact chip
  const ch = CHIPS.find(c => t >= c[0] && t < c[1]); const chip = $('chip');
  if (ch) { chip.innerHTML = `<b>—</b>${ch[2]}`; chip.style.opacity = win(t, ch[0], ch[1], 0.35, 0.35); chip.style.transform = `translateY(${(1 - easeOut(range(t, ch[0], ch[0] + 0.5))) * 14}px)`; } else chip.style.opacity = 0;
  // name card
  const cd = $('card'); cd.style.opacity = win(t, CARD[0], CARD[1], 0.4, 0.35); cd.style.transform = `translateY(${(1 - easeOut(range(t, CARD[0], CARD[0] + 0.6))) * 20}px)`;
  // map pins
  for (const [id, key, t0, t1, len] of MAPS) { const el = $(id), P = pins[key]; const op = P && P.z < 1 ? win(t, t0, t1, 0.3, 0.35) : 0; el.style.opacity = op; if (!op) continue;
    const k = easeOut(range(t, t0, t0 + 0.5)); el.style.left = P.x + 'px'; el.style.top = P.y + 'px'; const pin = el.querySelector('.pin'); if (pin) { pin.style.left = '-1px'; pin.style.top = -(len * k) + 'px'; pin.style.height = (len * k) + 'px'; }
    const tx = el.querySelector('.tx'); tx.style.position = 'absolute'; tx.style.left = (-210 + clamp(P.x, 250, 830) - P.x) + 'px'; tx.style.width = '420px'; tx.style.textAlign = 'center'; tx.style.top = (len ? -(len + 92) : -40) + 'px'; tx.style.opacity = range(t, t0 + 0.15, t0 + 0.4); }
  // muzzle flashes
  $('flash').style.opacity = FLASHES.reduce((m, f) => Math.max(m, 0.3 * Math.max(0, 1 - Math.abs(t - f - 0.02) / 0.09)), 0);
  // end card
  const en = $('end'); en.style.opacity = win(t, END[0], END[1] + 1, 0.6, 0.1); $('black').style.opacity = ease(range(t, BLACK[0], BLACK[1])); en.style.transform = `translateY(${(1 - easeOut(range(t, END[0], END[0] + 0.7))) * 22}px)`;
}

export function overlayEvents() {
  const ev = [];
  ev.push({ t: TITLE[0], kind: 'title' });
  HEADER.forEach((h, i) => { if (i > 0 && h[2] !== HEADER[i - 1][2]) ev.push({ t: h[0], kind: 'hdr' });  });
  DIST.forEach((k, i) => { if (i > 0 && k[1] !== DIST[i - 1][1]) { const t0 = DIST[i - 1][0], t1 = k[0]; for (let s = 1; s <= 10; s++) ev.push({ t: t0 + (t1 - t0) * s / 11, kind: 'tick', soft: 1 }); ev.push({ t: t1, kind: 'tick' }); } });
  for (const c of CHIPS) ev.push({ t: c[0], kind: 'chip' });
  ev.push({ t: END[0], kind: 'end' });
  return ev.sort((a, b) => a.t - b.t);
}

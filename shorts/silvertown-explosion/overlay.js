// On-screen graphics after the reference POV clips: a day-and-clock header at the top, a counter top-left, a title card,
// italic serif captions that build word by word with keywords in red, fact chips, map labels, the title reveal and an
// end card. Pure function of t. overlayEvents() lists the moments that get a sound.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const win = (t, a, b, fi = 0.35, fo = 0.35) => ease(range(t, a, a + fi)) * (1 - ease(range(t, b - fo, b)));

// ---- schedules ----
export const TITLE = [2.4, 3.92];
// [t0, t1, small caps line, big line]   big: a string, ['clock', from min, to min, t0, t1] or ['year', from, to, t0, t1]
const HEADER = [
  [0.3, 9.92, 'Friday · 19 January 1917', '6:52 pm'],
  [9.92, 13.85, 'Silvertown · East London', '1915–1917'],
  [13.85, 25.72, 'Friday · 19 January 1917', ['clock', 18 * 60 + 49, 18 * 60 + 52, 13.95, 18.45]],
  [25.72, 30.0, 'Saturday · 20 January 1917', 'The morning after'],
  [32.6, 35.8, 'Silvertown', '1915'],
  [35.8, 38.2, 'Silvertown', ['year', 1915, 1917, 35.95, 37.7]],
];
const HDR_ON = [[0.3, 30.0], [32.6, 38.2]];
// counter: [t0, t1, label, from, to, count t0, count t1, unit, sub]
const COUNTERS = [
  [16.65, 19.95, 'TNT in the plant', 0, 50, 16.8, 17.7, 'tons', 'about 50 tons'],
  [26.15, 28.0, 'Killed', 0, 73, 26.3, 27.25, '', 'people'],
  [28.0, 30.0, 'Injured', 0, 400, 28.05, 28.95, '+', 'more than 400'],
];
const CHIPS = [
  [4.55, 6.55, 'Zeppelins had bombed London since 1915'],
  [10.3, 13.7, 'Turned over to purifying TNT in 1915'],
  [15.45, 16.45, 'Chief chemist Andrea Angel helped workers out'],
  [20.4, 22.1, 'About 900 homes were destroyed'],
  [23.6, 25.6, 'The blast was heard up to 100 miles away'],
  [32.95, 35.65, 'Brunner Mond had opposed making TNT here'],
  [36.0, 38.1, 'The inquiry: a "totally unsuitable" site'],
];
// map labels pinned to points: [element id, key in pins, t0, t1, pin length px]
const MAPS = [
  ['mWorks', 'works', 10.05, 11.2, 80], ['mThames', 'thames', 10.25, 11.2, 0],
  ['mRuin', 'ruin', 8.55, 9.85, 90],
  ['mSil', 'sil', 23.45, 25.65, 70], ['mCity', 'city', 23.7, 25.65, 0], ['mWest', 'west', 23.85, 25.65, 0], ['mGreen', 'green', 24.15, 25.65, 0],
  ['mTNT', 'tnt', 32.8, 35.7, 80], ['mHomes', 'homes', 33.3, 35.7, 0],
];
export const BIG = [39.2, 43.45];
const END = [43.7, 47.0], BLACK = [46.15, 46.95];
// flashes: [time, strength] (the distant blast in the hook, the close one at the plant, a glimmer on the map)
export const FLASHES = [[1.94, 0.55], [18.5, 1.0], [23.4, 0.25]];
let CAPS = [];
export function setCaptions(c) { CAPS = c; }
function bigAt(spec, t) { if (typeof spec === 'string') return spec; const [kind, a, b, t0, t1] = spec; const v = Math.round(a + (b - a) * range(t, t0, t1));
  if (kind === 'clock') { const h = Math.floor(v / 60), m = v % 60; return `${h > 12 ? h - 12 : h}:${String(m).padStart(2, '0')} pm`; } return String(v); }
const fmt = n => Math.round(n).toLocaleString('en-US');

const capEls = [];
export function initOverlay() {
  const gc = $('grain'), gg = gc.getContext('2d');
  const tiles = Array.from({ length: 6 }, (_, k) => { const im = gg.createImageData(270, 480); let s = 99 + k * 7919; for (let i = 0; i < im.data.length; i += 4) { s = (s * 16807) % 2147483647; const v = (s / 2147483647) * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } return im; });
  initOverlay.grain = f => gg.putImageData(tiles[f % tiles.length], 0, 0);
  const cap = $('cap');
  CAPS.forEach(c => { const d = document.createElement('div'); d.style.display = 'none'; d.innerHTML = c.words.map(w => `<span class="w${w.k ? ' k' : ''}">${w.w}</span>`).join(' '); cap.appendChild(d); capEls.push(d); });
}

export function updateOverlay(t, pins = {}) {
  initOverlay.grain && initOverlay.grain(Math.round(t * 30));
  // header
  const Hh = HEADER.find(h => t >= h[0] && t < h[1]); const hdr = $('hdr');
  hdr.style.opacity = Hh ? HDR_ON.reduce((m, [a, b]) => Math.max(m, win(t, a, b, 0.35, 0.35)), 0) : 0;
  if (Hh) { $('hdrA').textContent = Hh[2]; $('hdrB').textContent = bigAt(Hh[3], t); }
  // title
  const ti = $('title'); ti.style.opacity = win(t, TITLE[0], TITLE[1], 0.3, 0.3); ti.style.transform = `translateY(${(1 - easeOut(range(t, TITLE[0], TITLE[0] + 0.6))) * 26}px)`;
  $('tRule').style.transform = `scaleX(${easeOut(range(t, TITLE[0] + 0.1, TITLE[0] + 0.7))})`;
  // counter
  { const C = COUNTERS.find(c => t >= c[0] && t < c[1]); const ctr = $('ctr');
    if (C) { ctr.style.opacity = win(t, C[0], C[1], 0.3, 0.3); $('ctrL').textContent = C[2]; const v = C[3] + (C[4] - C[3]) * easeOut(range(t, C[5], C[6])); $('ctrN').innerHTML = fmt(v) + (C[7] ? `<span class="u">${C[7]}</span>` : ''); $('ctrS').textContent = C[8];
      $('ctrR').style.transform = `scaleX(${(v - C[3]) / (C[4] - C[3]) * 0.85 + 0.15})`; } else ctr.style.opacity = 0; }
  // captions: words appear as they are spoken
  const ci = CAPS.findIndex(c => t >= c.s && t < c.e);
  capEls.forEach((d, i) => { d.style.display = i === ci ? 'block' : 'none'; });
  if (ci >= 0) { const c = CAPS[ci]; const ws = capEls[ci].children; const fade = 1 - range(t, c.e - 0.12, c.e);
    c.words.forEach((w, j) => { const k = easeOut(range(t, w.s - 0.08, w.s + 0.1)); ws[j].style.opacity = k * fade; ws[j].style.transform = `translateY(${(1 - k) * 10}px) scale(${0.92 + 0.08 * k})`; }); }
  $('cap').style.opacity = t > END[0] - 0.1 ? 0 : 1;
  // fact chip
  const ch = CHIPS.find(c => t >= c[0] && t < c[1] && c[2]); const chip = $('chip');
  if (ch) { $('chipT').textContent = ch[2]; chip.style.opacity = win(t, ch[0], ch[1], 0.3, 0.3); chip.style.transform = `translateX(-50%) translateY(${(1 - easeOut(range(t, ch[0], ch[0] + 0.45))) * 14}px)`; } else chip.style.opacity = 0;
  // map labels
  for (const [id, key, t0, t1, len] of MAPS) { const el = $(id), P = pins[key]; const op = P && P.z < 1 && P.vis !== false ? win(t, t0, t1, 0.3, 0.3) : 0; el.style.opacity = op; if (!op) continue;
    const k = easeOut(range(t, t0, t0 + 0.45)); el.style.left = P.x + 'px'; el.style.top = P.y + 'px'; const pin = el.querySelector('.pin'); if (pin) { pin.style.top = -(len * k) + 'px'; pin.style.height = (len * k) + 'px'; }
    const ty = len ? -(len + 80) : -30; const cx = clamp(P.x, 260, 820);
    const tx = el.querySelector('.tx'); tx.style.left = (-240 + cx - P.x) + 'px'; tx.style.top = ty + 'px'; tx.style.transform = `scale(${0.85 + 0.15 * k})`; }
  // the title reveal
  { const b = $('big'); b.style.opacity = win(t, BIG[0], BIG[1], 0.35, 0.4); b.style.transform = `scale(${0.94 + 0.06 * easeOut(range(t, BIG[0], BIG[0] + 0.6))})`;
    $('bigB').style.opacity = ease(range(t, BIG[0], BIG[0] + 0.4)); $('bigC').style.opacity = ease(range(t, 39.3, 39.65)); $('bigD').style.opacity = ease(range(t, 39.9, 40.25)); }
  // flashes
  $('flash').style.opacity = FLASHES.reduce((m, [f, s]) => Math.max(m, s * (t < f ? Math.max(0, 1 - (f - t) / 0.03) : Math.exp(-(t - f) / (0.12 + 0.25 * s)))), 0);
  // end card
  const en = $('end'); en.style.opacity = win(t, END[0], END[1] + 1, 0.6, 0.1); $('black').style.opacity = ease(range(t, BLACK[0], BLACK[1])); en.style.transform = `translateY(${(1 - easeOut(range(t, END[0], END[0] + 0.7))) * 22}px)`;
}

export function overlayEvents() {
  const ev = [];
  ev.push({ t: TITLE[0], kind: 'title' });
  HEADER.forEach((h, i) => { if (i === 0 || h[2] !== HEADER[i - 1][2] || h[0] !== HEADER[i - 1][1]) ev.push({ t: h[0], kind: 'hdr' }); });
  for (const C of COUNTERS) { const n = 10; for (let s = 1; s <= n; s++) ev.push({ t: C[5] + (C[6] - C[5]) * (1 - Math.cbrt(1 - s / n)), kind: 'tick', soft: s < n ? 1 : 0 }); }
  for (const c of CHIPS) if (c[2]) ev.push({ t: c[0], kind: 'chip' });
  ev.push({ t: BIG[0], kind: 'big' });
  ev.push({ t: END[0], kind: 'end' });
  return ev.sort((a, b) => a.t - b.t);
}

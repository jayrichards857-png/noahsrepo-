// On-screen graphics for The Great Molasses Flood, after the reference POV clips: a day-and-clock header at the top, a counter top-left, a title card,
// italic serif captions that build word by word with keywords in red, fact chips, map labels, the title reveal and an
// end card. Pure function of t. overlayEvents() lists the moments that get a sound.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const win = (t, a, b, fi = 0.35, fo = 0.35) => ease(range(t, a, a + fi)) * (1 - ease(range(t, b - fo, b)));

// ---- schedules ----
export const TITLE = [0.25, 2.45];
// [t0, t1, small caps line, big line]
const HEADER = [
  [10.4, 12.75, 'Wednesday · 15 January 1919', 'Commercial Street'],
  [33.4, 41.7, 'Before the flood', '1915 – 1918'],
  [41.85, 45.8, 'February 1919', 'Weeks later'],
];
const HDR_ON = [[10.4, 12.7], [33.4, 41.65], [41.85, 45.75]];
// counter: [t0, t1, label, from, to, count t0, count t1, unit, sub]
const COUNTERS = [
  [10.6, 12.7, 'Temperature', 2, 40, 10.7, 11.9, '°F', 'a sudden thaw after days near 2°F'],
  [13.0, 15.95, 'Molasses in the tank', 0, 2300000, 13.1, 14.9, 'gal', '50 ft tall · 90 ft across'],
  [18.0, 21.05, 'The wave', 0, 35, 18.1, 19.2, 'mph', 'up to 25 ft high'],
  [28.5, 31.2, 'Lives lost', 0, 21, 28.6, 29.8, '', 'about 150 people injured'],
];
const CHIPS = [
  [5.95, 8.25, ''],
  [21.3, 23.15, 'A fire station was knocked off its foundation'],
  [23.4, 25.25, 'Girders of the elevated railway buckled'],
  [26.75, 28.15, 'Horses were caught in the molasses'],
  [29.0, 31.2, 'Navy sailors from a nearby ship ran to help'],
  [33.6, 37.25, 'Neighbors collected the leaking molasses'],
  [37.5, 39.55, 'The company painted it brown to hide the leaks'],
  [39.7, 41.7, 'Never tested with water · its steel was too thin'],
  [42.1, 45.75, 'Firemen washed it away with salt water'],
];
// map labels pinned to points: [element id, key in pins, t0, t1, pin length px]
const MAPS = [
  ['mTank', 'tank', 6.0, 8.3, 90], ['mCH', 'ch', 6.6, 8.3, 60],
];
export const BIG = [46.05, 48.8];
const END = [48.85, 50.6], BLACK = [50.0, 50.55];
export const FLASHES = [];
export const PAST = [33.3, 41.75];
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
    if (C) { ctr.style.opacity = win(t, C[0], C[1], 0.3, 0.3); $('ctrL').textContent = C[2]; const v = C[3] + (C[4] - C[3]) * easeOut(range(t, C[5], C[6])); $('ctrN').innerHTML = (C[4] % 1 && v >= C[4] - 1e-6 ? Math.floor(C[4]) + '½' : fmt(Math.min(v, Math.floor(C[4])))) + (C[7] ? `<span class="u">${C[7]}</span>` : ''); $('ctrS').textContent = C[8];
      $('ctrR').style.transform = `scaleX(${C[4] === C[3] ? 0.15 : (v - C[3]) / (C[4] - C[3]) * 0.85 + 0.15})`; } else ctr.style.opacity = 0; }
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
    $('bigB').style.opacity = ease(range(t, BIG[0], BIG[0] + 0.4));  }
  // flashes
  $('flash').style.opacity = FLASHES.reduce((m, [f, s]) => Math.max(m, s * (t < f ? Math.max(0, 1 - (f - t) / 0.03) : Math.exp(-(t - f) / (0.12 + 0.25 * s)))), 0);
  // flashback grade: stronger sepia while we are in 1915-18
  { const k = Math.max(0, Math.min(1, (t - PAST[0]) / 0.3)) * (1 - Math.max(0, Math.min(1, (t - PAST[1]) / 0.3))); $('sepia').style.background = `rgba(120,84,40,${0.12 + 0.3 * k})`; $('warm').style.opacity = 1 + 0.4 * k; }
  // end card
  const en = $('end'); en.style.opacity = win(t, END[0], END[1] + 1, 0.6, 0.1); $('black').style.opacity = ease(range(t, BLACK[0], BLACK[1])); en.style.transform = `translateY(${(1 - easeOut(range(t, END[0], END[0] + 0.7))) * 22}px)`;
}

export function overlayEvents() {
  const ev = [];
  ev.push({ t: TITLE[0], kind: 'title' });
  HEADER.forEach((h, i) => { if (i === 0 || h[2] !== HEADER[i - 1][2] || h[0] !== HEADER[i - 1][1]) ev.push({ t: h[0], kind: 'hdr' }); });
  for (const C of COUNTERS) { const n = Math.min(10, Math.max(1, Math.round(C[4] - C[3]))); for (let s = 1; s <= n; s++) ev.push({ t: C[5] + (C[6] - C[5]) * (1 - Math.cbrt(1 - s / n)), kind: 'tick', soft: s < n ? 1 : 0 }); }
  for (const c of CHIPS) if (c[2]) ev.push({ t: c[0], kind: 'chip' });
  ev.push({ t: BIG[0], kind: 'big' });
  ev.push({ t: END[0], kind: 'end' });
  return ev.sort((a, b) => a.t - b.t);
}

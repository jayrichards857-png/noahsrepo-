// On-screen graphics for the Union Army Balloon Corps Short, after the reference POV clips: a place-and-date header, a counter top-left, a title card,
// italic serif captions that build word by word with keywords in red, fact chips, pin labels and an end card. Pure function of t.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const win = (t, a, b, fi = 0.35, fo = 0.35) => ease(range(t, a, a + fi)) * (1 - ease(range(t, b - fo, b)));

// ---- schedules ----
export const TITLE = [0.02, 2.3];
const HEADER = [[6.5, 8.55, 'Washington, D.C.', 'June 1861'], [9.8, 12.15, "The President's office", 'June 1861'], [15.25, 17.4, 'Washington, D.C.', 'July 1861'], [39.35, 42.0, 'The Potomac River', 'November 1861'], [42.05, 44.0, 'Virginia', 'Spring 1863']];
const HDR_ON = [[6.55, 8.5], [9.85, 12.1], [15.3, 17.35], [39.4, 41.95], [42.1, 43.95]];
// counter: [t0, t1, label, from, to, count t0, count t1, unit, sub, decimals, prefix, eased]
const COUNTERS = [[19.45, 22.5, 'Height above the camp', 0, 1000, 19.5, 22.3, 'ft', 'held by ropes the whole way', 0, '', 1]];
const CHIPS = [
  [8.65, 9.8, 'Thaddeus Lowe, balloonist, age 28'],
  [15.75, 17.3, 'A civilian post, paid $10 a day'],
  [17.55, 19.3, 'Portable wagons made the hydrogen gas'],
  [27.3, 29.15, 'The wire ran down beside the ropes'],
  [46.95, 48.8, 'The US Army bought its first airplane in 1909'],
];
const MAPS = [['mP', 'mP', 36.7, 39.28, 0, 60], ['mF', 'mF', 37.42, 39.28, 1, 66], ['mC', 'mC', 38.14, 39.28, 0, -92]];
export const SCOPE = [4.55, 6.45];
const END = [52.7, 55.2], BLACK = [54.88, 55.17];
// where a picture needs its middle, the words sit lower
const CAPY = [[0, 55.2, 1530]];
let CAPS = [];
export function setCaptions(c) { CAPS = c; }
function bigAt(spec, t) { if (typeof spec === 'string') return spec; const [kind, a, b, t0, t1] = spec; if (kind === 'list') { const k = Math.min(a.length - 1, Math.floor(range(t, b, t0) * a.length)); return a[k]; } const v = Math.round(a + (b - a) * range(t, t0, t1));
  if (kind === 'year') return String(v); if (kind === 'clock') { const h = Math.floor(v / 60), m = v % 60; return `${h}:${String(m).padStart(2, '0')} am`; } return String(v); }
const fmt = (n, big) => big ? Math.round(n).toLocaleString('en-US') : String(Math.round(n));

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
  // the telescope's round view
  { const sc = $('scope'); sc.style.opacity = t >= SCOPE[0] && t < SCOPE[1] ? 1 : 0; const b = 5 * Math.max(0, 1 - (t - SCOPE[0]) / 0.28) + 2 * Math.max(0, 1 - Math.abs(t - 5.62) / 0.12); $('stage').querySelector('canvas').style.filter = sc.style.opacity === '1' && b > 0.1 ? `blur(${b.toFixed(2)}px)` : 'none'; sc.style.transform = `translate(${(6 * Math.sin(t * 2.7)).toFixed(1)}px,${(5 * Math.sin(t * 3.4)).toFixed(1)}px)`; }
  { const k = Math.max(0, 1 - Math.abs(t - 47.0) / 0.3); $('flash').style.background = '#f6ecd4'; $('flash').style.opacity = ease(k); }   // a cloud blows past, and it is 1909
  // title
  const ti = $('title'); ti.style.opacity = win(t, TITLE[0], TITLE[1], 0.3, 0.3); ti.style.transform = `translateY(${(1 - easeOut(range(t, TITLE[0], TITLE[0] + 0.6))) * 26}px)`;
  $('tRule').style.transform = `scaleX(${easeOut(range(t, TITLE[0] + 0.1, TITLE[0] + 0.7))})`;
  // counter
  { const C = COUNTERS.find(c => t >= c[0] && t < c[1]); const ctr = $('ctr');
    if (C) { ctr.style.opacity = win(t, C[0], C[1], 0.3, 0.3); $('ctrL').textContent = C[2]; const steps = Array.isArray(C[5]) ? C[5].filter(x => t >= x).length : -1;
      const v = steps >= 0 ? C[3] + steps : C[3] + (C[4] - C[3]) * (C[11] ? ease : easeOut)(range(t, C[5], C[6])); $('ctrN').innerHTML = (C[10] || '') + (C[9] ? v.toFixed(C[9]) : fmt(v, Math.max(C[3], C[4]) >= 10000)) + (C[7] ? `<span class="u">${C[7] === 'days' && v === 1 ? 'day' : C[7]}</span>` : '');
      $('ctrS').textContent = Array.isArray(C[8]) ? C[8].slice(0, Math.max(1, steps)).join(' · ') : C[8]; if (Array.isArray(C[8]) && steps < 1) $('ctrS').textContent = '…';
      $('ctrR').style.transform = `scaleX(${C[4] === C[3] ? 0.02 : v / Math.max(C[3], C[4]) * 0.97 + 0.03})`; } else ctr.style.opacity = 0; }
  // captions: words appear as they are spoken
  const ci = CAPS.findIndex(c => t >= c.s && t < c.e);
  capEls.forEach((d, i) => { d.style.display = i === ci ? 'block' : 'none'; });
  if (ci >= 0) { const c = CAPS[ci]; const ws = capEls[ci].children; const fade = 1 - range(t, c.e - 0.12, c.e);
    c.words.forEach((w, j) => { const k = easeOut(range(t, w.s - 0.08, w.s + 0.1)); ws[j].style.opacity = k * fade; ws[j].style.transform = `translateY(${(1 - k) * 10}px) scale(${0.92 + 0.08 * k})`; }); }
  $('cap').style.top = (CAPY.find(c => t >= c[0] && t < c[1]) || [0, 0, 1230])[2] + 'px';
  $('cap').style.opacity = t > END[0] - 0.1 ? 0 : 1;
  // fact chip, just above the words
  $('chip').style.top = ((CAPY.find(c => t >= c[0] && t < c[1]) || [0, 0, 1500])[2] - 104) + 'px';
  const ch = CHIPS.find(c => t >= c[0] && t < c[1] && c[2]); const chip = $('chip');
  if (ch) { $('chipT').textContent = ch[2]; chip.style.opacity = win(t, ch[0], ch[1], 0.3, 0.3); chip.style.transform = `translateX(-50%) translateY(${(1 - easeOut(range(t, ch[0], ch[0] + 0.45))) * 14}px)`; } else chip.style.opacity = 0;
  // map labels, one beside each marker
  for (const [id, key, t0, t1, side, dy] of MAPS) { const el = $(id), P = pins[key]; const op = P && P.vis !== false ? win(t, t0, t1 + 0.3, 0.14, 0.2) : 0; el.style.opacity = op; if (!op) continue; el.style.left = (side === 0 ? clamp(P.x, 240, 840) : clamp(P.x + side * 26, 90, 990)) + 'px'; el.style.top = (P.y + (dy || 46)) + 'px'; el.style.transform = `translate(${side < 0 ? '-100%' : side ? '0' : '-50%'}, -50%) scale(${0.8 + 0.2 * easeOut(range(t, t0, t0 + 0.22))})`; el.style.transformOrigin = side < 0 ? '100% 50%' : side ? '0 50%' : '50% 50%'; }
  // end card
  const en = $('end'); en.style.opacity = win(t, END[0], END[1] + 1, 0.6, 0.1); $('black').style.opacity = ease(range(t, BLACK[0], BLACK[1])); en.style.transform = `translateY(${(1 - easeOut(range(t, END[0], END[0] + 0.7))) * 22}px)`;
}

export function overlayEvents() {
  const ev = [];
  ev.push({ t: TITLE[0], kind: 'title' });
  HEADER.forEach((h, i) => { if (i === 0 || h[2] !== HEADER[i - 1][2] || h[0] !== HEADER[i - 1][1]) ev.push({ t: h[0], kind: 'hdr' }); });
  for (const C of COUNTERS) { if (Array.isArray(C[5])) { C[5].forEach(x => ev.push({ t: x, kind: 'tick', soft: 0 })); continue; } const n = Math.min(13, Math.max(C[9] ? 12 : 1, Math.round(Math.abs(C[4] - C[3])))); for (let s = 1; s <= n; s++) ev.push({ t: C[5] + (C[6] - C[5]) * (1 - Math.cbrt(1 - s / n)), kind: 'tick', soft: s < n ? 1 : 0 }); }
  for (const m of MAPS) ev.push({ t: m[2], kind: 'pin' });
  for (const c of CHIPS) if (c[2]) ev.push({ t: c[0], kind: 'chip' });
  ev.push({ t: END[0], kind: 'end' });
  return ev.sort((a, b) => a.t - b.t);
}

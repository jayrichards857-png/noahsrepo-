// On-screen graphics for the 1647 Christmas-ban Short, after the reference POV clips: a place-and-date header, a year counter
// top-left, a title card, italic serif captions that build word by word with keywords in red, fact chips, map labels, a name
// plate, a printed ordinance page, two rubber-stamp style marks, a woodcut-style pamphlet and an end card. Pure function of t.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const win = (t, a, b, fi = 0.35, fo = 0.35) => ease(range(t, a, a + fi)) * (1 - ease(range(t, b - fo, b)));

// ---- schedules ----
export const TITLE = [0.12, 3.22];
const HEADER = [[5.45, 7.15, 'London', 'December 1647'], [20.4, 23.9, 'Saturday', '25 December 1647'], [23.95, 25.85, 'Canterbury, Kent', '25 December 1647'], [33.8, 36.35, 'London', '29 May 1660'], [36.45, 38.95, 'London', 'Christmas 1660']];
const HDR_ON = [[5.5, 7.15], [20.45, 25.8], [33.85, 36.35], [36.5, 38.95]];
// counter: [t0, t1, label, from, to, count t0, count t1, unit, sub]
const COUNTERS = [[31.05, 33.7, 'Year', 1647, 1660, 31.35, 33.0, '', 'still against the law']];
const CHIPS = [
  [7.35, 8.5, 'The king was a prisoner that year'],
  [8.75, 11.1, 'Parliament had beaten him in the Civil War'],
  [11.4, 13.75, 'Christmas used to last twelve days'],
  [20.75, 23.75, 'Canterbury: shut your shop, risk the stocks'],
  [24.2, 25.85, 'They wrecked the shops that had opened'],
  [28.6, 30.9, 'Plenty of people kept it behind closed doors'],
  [34.1, 36.3, 'Over 20,000 marched in with him'],
  [36.75, 38.85, 'The old ordinances were declared void'],
  [42.2, 43.3, 'Parliament passed it in June 1647'],
  [43.35, 44.85, 'He took power in 1653, and kept it'],
];
const MAPS = [['mLon', 'London', 26.22, 27.1, -1, 26], ['mCan', 'Canterbury', 26.4, 27.1, 1, 34], ['mIps', 'Ipswich', 26.55, 27.1, 1, -4], ['mNor', 'Norwich', 26.7, 27.1, 1, -22], ['mBur', 'Bury St Edmunds', 26.62, 27.1, -1, -18]];
export const NEWS = [18.62, 20.36];           // the printed ordinance
export const STAMPS = [['st0', 4.36, 5.36], ['st1', 19.02, 20.36]];
export const PRINTS = [[31.7, 33.75]];
const NAME = [40.62, 41.98];
const END = [44.95, 48.0], BLACK = [47.5, 47.96];
let CAPS = [];
export function setCaptions(c) { CAPS = c; }
function bigAt(spec, t) { if (typeof spec === 'string') return spec; const [kind, a, b, t0, t1] = spec; if (kind === 'list') { const k = Math.min(a.length - 1, Math.floor(range(t, b, t0) * a.length)); return a[k]; } const v = Math.round(a + (b - a) * range(t, t0, t1));
  if (kind === 'clock') { const h = Math.floor(v / 60), m = v % 60; return `${h}:${String(m).padStart(2, '0')} am`; } return String(v); }
const fmt = n => String(Math.round(n));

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
    if (C) { ctr.style.opacity = win(t, C[0], C[1], 0.3, 0.3); $('ctrL').textContent = C[2]; const steps = Array.isArray(C[5]) ? C[5].filter(x => t >= x).length : -1;
      const v = steps >= 0 ? C[3] + steps : C[3] + (C[4] - C[3]) * easeOut(range(t, C[5], C[6])); $('ctrN').innerHTML = (C[9] ? v.toFixed(C[9]) : fmt(Math.min(v, C[4]))) + (C[7] ? `<span class="u">${C[7] === 'days' && v === 1 ? 'day' : C[7]}</span>` : '');
      $('ctrS').textContent = Math.round(v) >= 1660 ? 'until the king came back' : Array.isArray(C[8]) ? C[8].slice(0, Math.max(1, steps)).join(' · ') : C[8]; if (Array.isArray(C[8]) && steps < 1) $('ctrS').textContent = '…';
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
  // map labels, one beside each marker
  for (const [id, key, t0, t1, side, dy] of MAPS) { const el = $(id), P = pins[key]; const op = P && P.vis !== false ? win(t, t0, t1 + 0.3, 0.14, 0.2) : 0; el.style.opacity = op; if (!op) continue; el.style.left = P.x + side * 26 + 'px'; el.style.top = P.y + dy + 'px'; el.style.transform = `translate(${side < 0 ? '-100%' : '0'}, -50%) scale(${0.8 + 0.2 * easeOut(range(t, t0, t0 + 0.22))})`; el.style.transformOrigin = side < 0 ? '100% 50%' : '0 50%'; }
  // name plate
  { const n = $('name'); n.style.opacity = win(t, NAME[0], NAME[1], 0.3, 0.25); n.style.transform = `translateY(${(1 - easeOut(range(t, NAME[0], NAME[0] + 0.6))) * 20}px)`; $('nmR').style.transform = `scaleX(${easeOut(range(t, NAME[0] + 0.1, NAME[0] + 0.6))})`; }
  // the printed ordinance slides up; the banned feast is marked in red
  { const n = $('news'), k = easeOut(range(t, NEWS[0], NEWS[0] + 0.42)), u = range(t, NEWS[0], NEWS[1]); n.style.opacity = win(t, NEWS[0], NEWS[1], 0.16, 0.22); n.style.transform = `translateY(${(1 - k) * 120}px) rotate(${-1.6 - (1 - k) * 4 + 0.6 * u}deg) scale(${1.06 - 0.06 * k + 0.03 * u})`; $('hi').style.backgroundSize = `${100 * easeOut(range(t, 19.42, 19.8))}% 62%`; }
  // stamps come down hard and settle
  for (const [id, a, b] of STAMPS) { const n = $(id), z = range(t, a, a + 0.13); n.style.opacity = (z > 0 ? Math.min(1, z * 2) : 0) * (1 - ease(range(t, b - 0.2, b))); n.style.transform = `translate(-50%, -50%) rotate(-8deg) scale(${2.0 - 1.0 * easeOut(z) + 0.02 * Math.sin(Math.min(1, range(t, a + 0.13, a + 0.4)) * Math.PI)})`; }
  // the pamphlet
  PRINTS.forEach(([a, b], i) => { const n = $('pr' + i), k = easeOut(range(t, a, a + 0.5)); n.style.opacity = win(t, a, b, 0.22, 0.3); n.style.transform = `translateY(${(1 - k) * 70}px) rotate(${2.6 * (2 - k)}deg) scale(${1.1 - 0.1 * k})`; });
  // end card
  const en = $('end'); en.style.opacity = win(t, END[0], END[1] + 1, 0.6, 0.1); $('black').style.opacity = ease(range(t, BLACK[0], BLACK[1])); en.style.transform = `translateY(${(1 - easeOut(range(t, END[0], END[0] + 0.7))) * 22}px)`;
}

export function overlayEvents() {
  const ev = [];
  ev.push({ t: TITLE[0], kind: 'title' });
  HEADER.forEach((h, i) => { if (i === 0 || h[2] !== HEADER[i - 1][2] || h[0] !== HEADER[i - 1][1]) ev.push({ t: h[0], kind: 'hdr' }); });
  for (const C of COUNTERS) { if (Array.isArray(C[5])) { C[5].forEach(x => ev.push({ t: x, kind: 'tick', soft: 0 })); continue; } const n = Math.min(13, Math.max(1, Math.round(C[4] - C[3]))); for (let s = 1; s <= n; s++) ev.push({ t: C[5] + (C[6] - C[5]) * (1 - Math.cbrt(1 - s / n)), kind: 'tick', soft: s < n ? 1 : 0 }); }
  ev.push({ t: NEWS[0], kind: 'news' }, { t: 19.42, kind: 'mark' }, { t: NAME[0], kind: 'name' }); for (const [, a] of STAMPS) ev.push({ t: a + 0.1, kind: 'stamp' }); for (const [a] of PRINTS) ev.push({ t: a + 0.12, kind: 'print' }); for (const m of MAPS) ev.push({ t: m[2], kind: 'pin' });
  for (const c of CHIPS) if (c[2]) ev.push({ t: c[0], kind: 'chip' });
  ev.push({ t: END[0], kind: 'end' });
  return ev.sort((a, b) => a.t - b.t);
}

// On-screen graphics for the Tsutomu Yamaguchi Short, after the reference POV clips: a day-and-clock header, a counter
// top-left, a title card, italic serif captions that build word by word with keywords in red, fact chips, a route map, a
// name plate, a survivor's-handbook page, two archive-style prints and an end card. Pure function of t.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const win = (t, a, b, fi = 0.35, fo = 0.35) => ease(range(t, a, a + fi)) * (1 - ease(range(t, b - fo, b)));

// ---- schedules ----
export const TITLE = [0.15, 4.1];
const HEADER = [[6.9, 9.25, 'Hiroshima, Japan', 'August 1945'], [9.25, 13.25, 'Hiroshima · 6 August 1945', ['clock', 494, 495, 10.95, 10.96]], [13.45, 15.5, 'Hiroshima · the next day', '7 August 1945'], [19.95, 21.7, 'Nagasaki · 9 August 1945', '11:02 am'], [31.2, 33.55, 'New York · 2006', 'aged 90'], [33.85, 38.85, 'Nagasaki · 2009', '24 March']];
const HDR_ON = [[6.9, 13.25], [13.45, 15.4], [19.95, 21.7], [31.3, 33.5], [33.85, 38.75]];
// counter: [t0, t1, label, from, to, count t0, count t1, unit, sub, decimals]
const COUNTERS = [
  [18.1, 19.8, 'After Hiroshima', 0, 3, [18.44, 18.72, 19.02], 0, 'days', ['7 August', '8 August', '9 August']],
  [22.0, 25.3, 'Atomic bombings survived', 1, 2, 23.5, 23.75, '', 'each time about 3 km from the blast'],
];
const CHIPS = [
  [7.6, 9.2, 'On a three-month work trip for Mitsubishi'],
  [9.5, 11.0, 'He saw a bomber and two small parachutes'],
  [11.9, 13.3, 'He was about 3 km (1.9 miles) away'],
  [13.7, 15.45, 'Burns, burst eardrums, temporary blindness'],
  [15.75, 17.9, 'About 300 km away, home by train'],
  [20.0, 20.92, 'His boss doubted one bomb could do that'],
  [25.6, 26.6, 'He spent years in bandages'],
  [26.85, 28.65, 'He went back to designing oil tankers'],
  [29.1, 31.1, 'In his eighties he wrote a memoir and poems'],
  [31.4, 33.55, 'At a UN screening he pleaded for abolition'],
];
const MAPS = [];
export const INSETS = [['inset', 15.6, 17.95]];
const ROUTE = [15.95, 17.2];
export const NEWS = [34.3, 38.9];           // the handbook page
export const PRINTS = [[39.9, 42.35], [40.45, 42.35]];
const NAME = [4.45, 6.75];
const END = [46.35, 50.0], BLACK = [49.45, 49.95];
export const FLASHES = [[1.06, 0.95], [2.22, 0.95], [11.28, 1.15], [20.94, 1.15]];
let CAPS = [];
export function setCaptions(c) { CAPS = c; }
function bigAt(spec, t) { if (typeof spec === 'string') return spec; const [kind, a, b, t0, t1] = spec; if (kind === 'list') { const k = Math.min(a.length - 1, Math.floor(range(t, b, t0) * a.length)); return a[k]; } const v = Math.round(a + (b - a) * range(t, t0, t1));
  if (kind === 'clock') { const h = Math.floor(v / 60), m = v % 60; return `${h}:${String(m).padStart(2, '0')} am`; } return String(v); }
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
  $('tTop').textContent = t < 2.18 ? 'Hiroshima · 6 August 1945' : 'Nagasaki · 9 August 1945'; $('tRule').style.transform = `scaleX(${easeOut(range(t, TITLE[0] + 0.1, TITLE[0] + 0.7))})`;
  // counter
  { const C = COUNTERS.find(c => t >= c[0] && t < c[1]); const ctr = $('ctr');
    if (C) { ctr.style.opacity = win(t, C[0], C[1], 0.3, 0.3); $('ctrL').textContent = C[2]; const steps = Array.isArray(C[5]) ? C[5].filter(x => t >= x).length : -1;
      const v = steps >= 0 ? C[3] + steps : C[3] + (C[4] - C[3]) * easeOut(range(t, C[5], C[6])); $('ctrN').innerHTML = (C[9] ? v.toFixed(C[9]) : fmt(Math.min(v, C[4]))) + (C[7] ? `<span class="u">${C[7] === 'days' && v === 1 ? 'day' : C[7]}</span>` : '');
      $('ctrS').textContent = Array.isArray(C[8]) ? C[8].slice(0, Math.max(1, steps)).join(' · ') : C[8]; if (Array.isArray(C[8]) && steps < 1) $('ctrS').textContent = '…';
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
  // the route map: the railway line home draws on in red
  for (const [id, a, b] of INSETS) { const m = $(id); m.style.opacity = win(t, a, b, 0.35, 0.3); m.style.transform = `translateY(${(1 - easeOut(range(t, a, a + 0.5))) * 18}px)`; }
  $('rt').setAttribute('stroke-dashoffset', String(1 - ease(range(t, ROUTE[0], ROUTE[1])))); $('rtN').setAttribute('opacity', String(ease(range(t, ROUTE[1] - 0.15, ROUTE[1] + 0.1))));
  // his name, in Japanese and English
  { const n = $('name'); n.style.opacity = win(t, NAME[0], NAME[1], 0.35, 0.3); n.style.transform = `translateY(${(1 - easeOut(range(t, NAME[0], NAME[0] + 0.6))) * 20}px)`; $('nmR').style.transform = `scaleX(${easeOut(range(t, NAME[0] + 0.15, NAME[0] + 0.8))})`; }
  // the handbook page: the first entry is there, the second is written in, then the seal comes down
  { const n = $('news'), k = easeOut(range(t, NEWS[0], NEWS[0] + 0.55)), u = range(t, NEWS[0], NEWS[1]); n.style.opacity = win(t, NEWS[0], NEWS[1], 0.25, 0.35);
    n.style.transform = `translateY(${(1 - k) * -80}px) rotate(${-1.4 - (1 - k) * 5 + 0.6 * u}deg) scale(${1.1 - 0.1 * k + 0.03 * u})`; $('hbW').style.clipPath = `inset(0 ${100 - 100 * ease(range(t, 35.3, 36.5))}% 0 0)`; const z = range(t, 37.02, 37.2); $('seal').style.opacity = z > 0 ? 1 : 0; $('seal').style.transform = `rotate(-9deg) scale(${1.9 - 0.9 * easeOut(z)})`; $('hi').style.opacity = ease(range(t, 36.55, 36.95)); $('hi').style.backgroundSize = `${100 * easeOut(range(t, 37.7, 38.3))}% 62%`; }
  // two archive-style prints of the blasts
  PRINTS.forEach(([a, b], i) => { const n = $('pr' + i), k = easeOut(range(t, a, a + 0.45)); n.style.opacity = win(t, a, b, 0.18, 0.3); n.style.transform = `translateY(${(1 - k) * -60}px) rotate(${(i ? 3.2 : -3.6) * (2 - k)}deg) scale(${1.15 - 0.15 * k})`; });
  // flashes
  $('flash').style.opacity = FLASHES.reduce((m, [f, s]) => Math.max(m, s * (t < f ? Math.max(0, 1 - (f - t) / 0.03) : Math.min(1, 1.25 * Math.exp(-(t - f) / (0.10 + 0.16 * s))))), 0);
  // end card
  const en = $('end'); en.style.opacity = win(t, END[0], END[1] + 1, 0.6, 0.1); $('black').style.opacity = ease(range(t, BLACK[0], BLACK[1])); en.style.transform = `translateY(${(1 - easeOut(range(t, END[0], END[0] + 0.7))) * 22}px)`;
}

export function overlayEvents() {
  const ev = [];
  ev.push({ t: TITLE[0], kind: 'title' });
  HEADER.forEach((h, i) => { if (i === 0 || h[2] !== HEADER[i - 1][2] || h[0] !== HEADER[i - 1][1]) ev.push({ t: h[0], kind: 'hdr' }); });
  for (const C of COUNTERS) { if (Array.isArray(C[5])) { C[5].forEach(x => ev.push({ t: x, kind: 'tick', soft: 0 })); continue; } const n = Math.min(10, Math.max(1, Math.round(C[4] - C[3]))); for (let s = 1; s <= n; s++) ev.push({ t: C[5] + (C[6] - C[5]) * (1 - Math.cbrt(1 - s / n)), kind: 'tick', soft: s < n ? 1 : 0 }); }
  ev.push({ t: ROUTE[0], kind: 'route' }, { t: NEWS[0], kind: 'news' }, { t: 35.3, kind: 'pen' }, { t: 37.1, kind: 'stamp' }, { t: 37.7, kind: 'mark' }, { t: NAME[0], kind: 'name' }); for (const [, a] of INSETS) ev.push({ t: a, kind: 'inset' }); for (const [a] of PRINTS) ev.push({ t: a + 0.12, kind: 'print' });
  for (const c of CHIPS) if (c[2]) ev.push({ t: c[0], kind: 'chip' });
  ev.push({ t: END[0], kind: 'end' });
  return ev.sort((a, b) => a.t - b.t);
}

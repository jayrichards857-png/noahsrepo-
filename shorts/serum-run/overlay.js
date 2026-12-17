// On-screen graphics for The Serum Run, after the reference POV clips: a day-and-clock header at the top, a counter top-left, a title card,
// italic serif captions that build word by word with keywords in red, fact chips, map labels, the title reveal and an
// end card. Pure function of t. overlayEvents() lists the moments that get a sound.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const win = (t, a, b, fi = 0.35, fo = 0.35) => ease(range(t, a, a + fi)) * (1 - ease(range(t, b - fo, b)));

// ---- schedules ----
export const TITLE = [0.35, 3.15];
// [t0, t1, small caps line, big line]
const HEADER = [
  [0.3, 5.7, 'Nome, Alaska', 'January 1925'],
  [15.6, 19.1, 'Tuesday · 27 January 1925', '9:00 pm'],
  [23.2, 28.4, 'Saturday · 31 January 1925', 'Norton Sound'],
  [28.4, 31.8, 'Sunday · 1 February 1925', 'Bluff → Nome'],
  [31.8, 37.7, 'Monday · 2 February 1925', '5:30 am'],
  [39.8, 42.4, 'Thursday · 17 December 1925', 'New York'],
];
const HDR_ON = [[3.2, 5.6], [15.6, 19.05], [23.2, 37.6], [39.8, 42.35]];
// counter: [t0, t1, label, from, to, count t0, count t1, unit, sub]
const COUNTERS = [
  [7.5, 9.35, 'Nenana to Nome', 0, 674, 7.6, 8.7, 'miles', 'by dog sled, in winter'],
  [19.4, 23.1, 'Relay teams', 0, 20, 19.5, 22.4, '', 'about 150 dogs in all'],
  [25.3, 28.35, "Togo's team ran", 0, 250, 25.4, 26.6, '+ mi', 'more than any other team'],
  [29.0, 31.75, 'The last leg', 0, 53, 29.1, 30.0, 'miles', 'at night, in a blizzard'],
  [32.3, 35.3, 'Nenana to Nome in', 0, 127.5, 32.4, 33.6, 'hours', 'five and a half days'],   // 127½ hours (Alaska State Archives)
];
const CHIPS = [
  [3.5, 5.6, "Nome's only antitoxin had expired"],
  [10.0, 13.1, 'Temperatures fell below −40°'],
  [16.0, 17.6, 'The serum came north by train'],
  [17.75, 19.05, 'First leg: musher Bill Shannon'],
  [23.4, 25.05, "Togo · Leonhard Seppala's lead dog"],
  [28.65, 31.75, "Balto · Gunnar Kaasen's lead dog"],
  [35.6, 37.6, 'Kaasen handed it to Dr Curtis Welch'],
  [37.95, 39.75, 'The serum stopped the outbreak'],
  [40.05, 42.35, 'Balto was there for the unveiling'],
  [42.7, 45.1, '20 mushers · about 150 dogs'],
];
// map labels pinned to points: [element id, key in pins, t0, t1, pin length px]
const MAPS = [
  ['mNome', 'nome', 5.85, 9.35, 90], ['mAnch', 'anch', 6.8, 9.35, 70], ['mNen', 'nenana', 7.35, 9.35, 60], ['mRoute', 'mid', 8.0, 9.35, 0],
  ['mNome2', 'nome2', 19.3, 23.15, 80], ['mNen2', 'nenana2', 19.3, 23.15, 80], ['mShak2', 'shak2', 21.4, 23.15, 0],
];
export const BIG = [999, 1000];
const END = [46.3, 48.6], BLACK = [47.85, 48.55];
export const FLASHES = [[40.62, 0.3], [41.75, 0.24]];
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
    $('bigB').style.opacity = ease(range(t, BIG[0], BIG[0] + 0.4));  }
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

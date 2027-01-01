// On-screen graphics for the lost letter Short, after the reference POV clips: a place-and-date header, a counter top-left, a title card,
// italic serif captions that build word by word with keywords in red, fact chips and an end card. Pure function of t.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const win = (t, a, b, fi = 0.35, fo = 0.35) => ease(range(t, a, a + fi)) * (1 - ease(range(t, b - fo, b)));

// ---- schedules ----
export const TITLE = [-0.3, 2.96];
const HEADER = [[4.76, 6.28, 'Bath, England', 'February 1916'], [18.5, 21.26, 'Crystal Palace, London', '2021']];
const HDR_ON = [[4.8, 6.26], [18.56, 21.2]];
// the year runs with the rooms sliding past above the letter
const YK = [[14.74, 15.04, 1916, 1928], [15.28, 15.58, 1928, 1941], [15.82, 16.12, 1941, 1953], [16.36, 16.66, 1953, 1969], [16.9, 17.2, 1969, 1987], [17.44, 17.74, 1987, 2021]];
const COUNTERS = [[14.4, 18.4, 'Still missing', 1916, 2021, 14.74, 17.74, '', '', 0, 'y', YK]];
const CHIPS = [
  [6.95, 8.28, 'Postmarked Bath, 6 February 1916'],
  [11.22, 12.56, 'South London, the next morning'],
  [12.72, 14.28, 'One theory: it slipped away at the sorting office'],
  [21.55, 23.9, 'In with the day’s post, 105 years late'],
  [26.55, 28.35, 'A king on the stamp, not a queen'],
  [29.0, 31.02, 'Her husband Oswald was a stamp dealer'],
  [31.5, 33.9, '“…most miserable here with a very heavy cold”'],
  [40.35, 42.16, 'The postmark said ’16. They first thought: 2016'],
  [43.0, 45.1, '“…we are uncertain what has happened”'],
  [47.75, 49.62, 'They took it to a local history magazine'],
];
const END = [51.78, 53.6], BLACK = [53.2, 53.56];
// where a picture needs its middle, the words sit lower
const CAPY = [[0, 1.62, 1610], [1.62, 3.0, 1500], [3.0, 4.74, 1480], [4.74, 6.3, 1560], [6.3, 8.34, 1560], [8.34, 11.12, 1500], [11.12, 12.6, 1500], [12.6, 14.33, 1610], [14.33, 18.44, 1130], [18.44, 21.3, 1500], [21.3, 23.96, 1620], [23.96, 28.43, 290], [28.43, 45.16, 1560], [45.16, 47.5, 1560], [47.5, 49.7, 1620], [49.7, 51.9, 1560]];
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

export function updateOverlay(t) {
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
      const v = Array.isArray(C[11]) ? C[11].reduce((a, [p, q, y0, y1]) => t >= p ? y0 + (y1 - y0) * (x => x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2)(range(t, p, q)) : a, C[3]) : steps >= 0 ? C[3] + steps : C[3] + (C[4] - C[3]) * (C[11] === 2 ? x => x : C[11] ? ease : easeOut)(range(t, C[5], C[6])); $('ctrN').innerHTML = (C[10] === 'y' ? '' : C[10] || '') + (C[9] ? v.toFixed(C[9]) : C[10] === 'y' ? String(Math.round(v)) : fmt(v, Math.max(C[3], C[4]) >= 1000)) + (C[7] ? `<span class="u">${Math.round(v) === 1 && /s$/.test(C[7]) ? C[7].slice(0, -1) : C[7]}</span>` : '');
      $('ctrS').textContent = Array.isArray(C[8]) ? C[8].slice(0, Math.max(1, steps)).join(' · ') : C[8]; if (Array.isArray(C[8]) && steps < 1) $('ctrS').textContent = '…';
      $('ctrR').style.transform = `scaleX(${C[4] === C[3] ? 0 : (C[10] === 'y' ? (v - C[3]) / (C[4] - C[3]) : v / Math.max(C[3], C[4])) * 0.97 + 0.03})`; } else ctr.style.opacity = 0; }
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
  // end card
  const en = $('end'); en.style.opacity = win(t, END[0], END[1] + 1, 0.6, 0.1); $('black').style.opacity = ease(range(t, BLACK[0], BLACK[1])); en.style.transform = `translateY(${(1 - easeOut(range(t, END[0], END[0] + 0.7))) * 22}px)`;
}

export function overlayEvents() {
  const ev = [];
  ev.push({ t: TITLE[0], kind: 'title' });
  HEADER.forEach((h, i) => { if (i === 0 || h[2] !== HEADER[i - 1][2] || h[0] !== HEADER[i - 1][1]) ev.push({ t: h[0], kind: 'hdr' }); });
  for (const C of COUNTERS) { if (Array.isArray(C[11])) { C[11].forEach(k => ev.push({ t: k[0], kind: 'era' })); continue; } if (Array.isArray(C[5])) { C[5].forEach(x => ev.push({ t: x, kind: 'tick', soft: 0 })); continue; } const n = Math.min(13, Math.max(C[9] ? 12 : 1, Math.round(Math.abs(C[4] - C[3])))); for (let s = 1; s <= n; s++) ev.push({ t: C[5] + (C[6] - C[5]) * (1 - Math.cbrt(1 - s / n)), kind: 'tick', soft: s < n ? 1 : 0 }); }
  for (const c of CHIPS) if (c[2]) ev.push({ t: c[0], kind: 'chip' });
  ev.push({ t: END[0], kind: 'end' });
  return ev.sort((a, b) => a.t - b.t);
}

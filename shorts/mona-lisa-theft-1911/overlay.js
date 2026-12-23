// On-screen graphics for the Mona Lisa Short, after the reference POV clips: a day-and-date header, a days-missing counter
// top-left, a title card, italic serif captions that build word by word with keywords in red, fact chips, plan and map labels,
// a sepia homecoming photograph and an end card. Pure function of t.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const win = (t, a, b, fi = 0.35, fo = 0.35) => ease(range(t, a, a + fi)) * (1 - ease(range(t, b - fo, b)));

// ---- schedules ----
export const TITLE = [0.12, 3.3];
const HEADER = [[4.98, 6.32, 'Tuesday', '22 August 1911'], [6.34, 10.95, 'The day before', '21 August 1911'], [25.0, 27.2, 'Paris to Florence', 'December 1913'], [33.65, 35.3, 'Florence', '12 December 1913'], [35.32, 36.8, 'Paris', '4 January 1914'], [40.15, 42.92, 'The Louvre', '1911'], [42.94, 44.35, 'The Louvre', '1914'], [44.4, 46.0, 'The Louvre', 'Today']];
const HDR_ON = [[5.02, 6.3], [6.45, 10.85], [25.05, 27.15], [33.7, 35.28], [35.36, 36.78], [40.2, 42.9], [42.96, 44.3], [44.44, 45.95]];
// counter: [t0, t1, label, from, to, count t0, count t1, unit, sub]
const COUNTERS = [[5.05, 6.28, 'Days missing', 1, 1, 5.1, 5.2, '', 'and nobody knew'], [22.75, 24.85, 'Days missing', 1, 842, 22.95, 24.5, '', 'still in his room'], [33.75, 35.28, 'Days missing', 842, 844, 33.95, 34.4, '', 'the search is over']];
const CHIPS = [
  [5.0, 6.36, 'Nobody raised the alarm until the next day'],
  [6.7, 8.35, 'He left her frame on a service stairway'],
  [8.75, 10.85, 'Nobody stopped him on the way out'],
  [12.95, 15.4, 'Museum staff wore white smocks like his'],
  [15.8, 17.35, 'Italian, 29 years old at the time'],
  [17.6, 19.1, 'He likely helped build her glass case'],
  [19.35, 20.65, 'On Mondays the Louvre was closed'],
  [20.95, 22.65, 'A detective wrote his report on this table'],
  [23.0, 24.8, 'She spent most of that time in a trunk'],
  [27.45, 29.3, 'He signed his letter “Leonardo”'],
  [29.65, 31.5, 'The head of the Uffizi came to check her too'],
  [31.8, 33.5, 'First they took her for “safekeeping”'],
  [33.9, 35.25, 'He served about seven months'],
  [38.2, 40.05, 'In 1911 she was not yet a household name'],
  [40.35, 42.85, 'Thousands queued to see an empty wall'],
  [43.05, 44.3, 'Huge crowds came when she was back'],
];
const MAPS = [['mSal', 'salon', 19.45, 20.6, 1, 0], ['mSta', 'stairs', 20.34, 20.6, 1, 0], ['mPar', 'paris', 25.05, 26.2, -1, -6], ['mFlo', 'florence', 26.95, 27.1, -1, 0]];
export const PRINT = [36.72, 37.62], PRINTS = [PRINT];
const END = [46.05, 49.0], BLACK = [48.55, 48.97];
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
  // map labels, one beside each marker
  for (const [id, key, t0, t1, side, dy] of MAPS) { const el = $(id), P = pins[key]; const op = P && P.vis !== false ? win(t, t0, t1 + 0.3, 0.14, 0.2) : 0; el.style.opacity = op; if (!op) continue; el.style.left = P.x + side * 26 + 'px'; el.style.top = P.y + dy + 'px'; el.style.transform = `translate(${side < 0 ? '-100%' : '0'}, -50%) scale(${0.8 + 0.2 * easeOut(range(t, t0, t0 + 0.22))})`; el.style.transformOrigin = side < 0 ? '100% 50%' : '0 50%'; }
  // the photograph
  PRINTS.forEach(([a, b], i) => { const n = $('pr' + i), k = easeOut(range(t, a, a + 0.5)); n.style.opacity = win(t, a, b, 0.22, 0.3); n.style.transform = `translateY(${(1 - k) * 70}px) rotate(${-2.2 * (2.4 - k * 1.4)}deg) scale(${1.14 - 0.14 * k + 0.02 * range(t, a, b)})`; });
  // end card
  const en = $('end'); en.style.opacity = win(t, END[0], END[1] + 1, 0.6, 0.1); $('black').style.opacity = ease(range(t, BLACK[0], BLACK[1])); en.style.transform = `translateY(${(1 - easeOut(range(t, END[0], END[0] + 0.7))) * 22}px)`;
}

export function overlayEvents() {
  const ev = [];
  ev.push({ t: TITLE[0], kind: 'title' });
  HEADER.forEach((h, i) => { if (i === 0 || h[2] !== HEADER[i - 1][2] || h[0] !== HEADER[i - 1][1]) ev.push({ t: h[0], kind: 'hdr' }); });
  for (const C of COUNTERS) { if (Array.isArray(C[5])) { C[5].forEach(x => ev.push({ t: x, kind: 'tick', soft: 0 })); continue; } const n = Math.min(13, Math.max(1, Math.round(C[4] - C[3]))); for (let s = 1; s <= n; s++) ev.push({ t: C[5] + (C[6] - C[5]) * (1 - Math.cbrt(1 - s / n)), kind: 'tick', soft: s < n ? 1 : 0 }); }
  for (const [a] of PRINTS) ev.push({ t: a + 0.12, kind: 'print' }); for (const m of MAPS) ev.push({ t: m[2], kind: 'pin' });
  for (const c of CHIPS) if (c[2]) ev.push({ t: c[0], kind: 'chip' });
  ev.push({ t: END[0], kind: 'end' });
  return ev.sort((a, b) => a.t - b.t);
}

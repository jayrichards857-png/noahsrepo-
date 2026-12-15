// On-screen graphics in the SunshineStudios palette (golden yellow, warm orange, cream, dark accents), after the reference
// POV style: small caps over a big date at the top, a journey bar (1998 -> 2026) under it, a counter top-left, a title card,
// a name card, captions that build word by word with keywords in gold, fact chips, map labels and an end card.
// Pure function of t. overlayEvents() lists the moments that get a sound.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const win = (t, a, b, fi = 0.35, fo = 0.35) => ease(range(t, a, a + fi)) * (1 - ease(range(t, b - fo, b)));

// ---- schedules ----
export const TITLE = [0.25, 4.95];
// [t0, t1, small caps line, big line]   big line: a string, or ['year', from, to, t0, t1]
const HEADER = [
  [12.45, 18.4, 'Punta Arenas · Chile', '1 Nov 1998'],
  [18.4, 23.85, 'Patagonia · Chile', '1998'],
  [23.85, 27.45, 'South America', '1999'],
  [27.45, 29.0, 'Darién Gap · Panama', '2001'],
  [29.0, 30.55, 'Mexico', '2002'],
  [30.55, 34.3, 'Bering Strait', 'March 2006'],
  [34.3, 38.65, 'Kazakhstan', '2024'],
  [38.65, 43.25, 'Caspian Sea', '2024'],
  [43.25, 47.85, 'The years go by', ['year', 1998, 2026, 43.35, 46.75]],
  [47.85, 50.55, 'English Channel', '2026'],
  [50.55, 56.0, 'Hull · England', '2 Nov 2026'],
];
// the journey bar: the year shown on it at each time (it stays on the last value)
const YEARS = [[12.45, 1998], [23.9, 1999], [27.5, 2001], [29.05, 2002], [30.6, 2006], [34.35, 2024], [43.35, 2024], [43.36, 1998], [46.75, 2026], [56.0, 2026]];
const BAR = [12.6, 55.8];
// counter: [t0, t1, label, from, to, count t0, count t1, unit, sub]
const COUNTERS = [
  [39.0, 43.15, 'Days at sea', 1, 31, 39.2, 41.5, '', 'across the Caspian'],
  [56.1, 64.6, 'Miles on foot', 0, 31000, 56.3, 58.6, '', 'about 50,000 km'],
];
export const CARD = [13.15, 16.9];
const CHIPS = [
  [16.95, 18.35, 'He pulled a two-wheeled cart of supplies'],
  [19.0, 23.7, 'His rule: no transport to move forward'],
  [24.6, 27.35, 'Visa bans and closed borders stalled him for years'],
  [31.2, 34.2, 'March 2006: about 14 days across the ice'],
  [34.6, 36.35, 'Russia and Iran were closed to him'],
  [42.0, 43.15, 'About 288 km, with Angela Maxwell'],
  [48.3, 50.5, 'About 20 hours in the water, over three days'],
  [56.6, 59.0, ''],
];
// map labels pinned to points on the globe: [element id, key in pins, t0, t1, pin length px]
const MAPS = [
  ['mPA', 'pa', 8.0, 9.35, 70], ['mHull', 'hull', 11.45, 12.35, 70],
  ['mRu', 'ru', 34.5, 36.35, 0], ['mIr', 'ir', 34.7, 36.35, 0], ['mKz', 'kz', 34.4, 36.35, 0], ['mAz', 'az', 35.6, 36.35, 0],
  ['mSA', 'sa', 59.05, 64.6, 0], ['mNA', 'na', 59.3, 64.6, 0], ['mAs', 'as', 59.55, 64.6, 0], ['mEu', 'eu', 59.8, 64.6, 0],
];
// red crosses over things that were not an option: [element id, key in pins, t0, t1]
// a cross with a label id sits just left of that label (like a bullet), so the name stays readable
const XS = [['xPlane', 'plane', 6.05, 6.95], ['xShort', 'short', 7.0, 8.0], ['xRu', 'ru', 34.95, 36.35, 'mRu'], ['xIr', 'ir', 35.15, 36.35, 'mIr']];
export const BIG = [62.7, 64.55];          // '28 years'
const END = [67.55, 71.0], BLACK = [69.9, 70.85];
export const FLASHES = [26.12];
let CAPS = [];
export function setCaptions(c) { CAPS = c; }
function bigAt(spec, t) { if (typeof spec === 'string') return spec; const [, a, b, t0, t1] = spec; return String(Math.round(a + (b - a) * range(t, t0, t1))); }
function yearAt(t) { let i = 0; while (i < YEARS.length - 1 && t >= YEARS[i + 1][0]) i++; const [t0, a] = YEARS[i], [t1, b] = YEARS[Math.min(YEARS.length - 1, i + 1)];
  if (i === YEARS.length - 1 || a === b || b < a) return a; if (t1 - t0 < 0.05) return a; return a + (b - a) * (t0 === 43.36 ? range(t, t0, t1) : ease(range(t, t0, Math.min(t1, t0 + 0.6)))); }
const fmt = n => Math.round(n).toLocaleString('en-US');

const capEls = [];
export function initOverlay() {
  const gc = $('grain'), gg = gc.getContext('2d');
  const tiles = Array.from({ length: 6 }, (_, k) => { const im = gg.createImageData(270, 480); let s = 99 + k * 7919; for (let i = 0; i < im.data.length; i += 4) { s = (s * 16807) % 2147483647; const v = (s / 2147483647) * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } return im; });
  initOverlay.grain = f => gg.putImageData(tiles[f % tiles.length], 0, 0);
  const cap = $('cap');
  CAPS.forEach(c => { const d = document.createElement('div'); d.style.display = 'none'; d.innerHTML = c.words.map(w => `<span class="w${w.k ? ' k' : ''}">${w.w}</span>`).join(' '); cap.appendChild(d); capEls.push(d); });
  // journey bar ticks
  const ticks = $('barTicks'); for (const y of [1998, 2006, 2016, 2026]) { const d = document.createElement('div'); d.className = 'tick'; d.style.left = ((y - 1998) / 28 * 100) + '%'; ticks.appendChild(d); }
}

export function updateOverlay(t, pins = {}) {
  initOverlay.grain && initOverlay.grain(Math.round(t * 30));
  // header
  const Hh = HEADER.find(h => t >= h[0] && t < h[1]); const hdr = $('hdr');
  hdr.style.opacity = Hh ? win(t, HEADER[0][0], 56.0, 0.35, 0.35) : 0;
  if (Hh) { $('hdrA').textContent = Hh[2]; $('hdrB').textContent = bigAt(Hh[3], t); }
  // journey bar
  { const b = $('bar'), y = yearAt(t), k = (y - 1998) / 28; b.style.opacity = win(t, BAR[0], BAR[1], 0.4, 0.4);
    $('barFill').style.width = (k * 100) + '%'; $('barDot').style.left = (k * 100) + '%'; $('barY').textContent = Math.round(y); }
  // title
  const ti = $('title'); const tk = win(t, TITLE[0], TITLE[1], 0.45, 0.4); ti.style.opacity = tk; ti.style.transform = `translateY(${(1 - easeOut(range(t, TITLE[0], TITLE[0] + 0.7))) * 26}px)`;
  // counter
  { const C = COUNTERS.find(c => t >= c[0] && t < c[1]); const ctr = $('ctr');
    if (C) { ctr.style.opacity = win(t, C[0], C[1], 0.35, 0.35); $('ctrL').textContent = C[2]; const v = C[3] + (C[4] - C[3]) * easeOut(range(t, C[5], C[6])); $('ctrN').innerHTML = fmt(v) + (C[7] ? `<span class="u">${C[7]}</span>` : ''); $('ctrS').textContent = C[8];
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
  // name card
  const cd = $('card'); cd.style.opacity = win(t, CARD[0], CARD[1], 0.4, 0.35); cd.style.transform = `translateY(${(1 - easeOut(range(t, CARD[0], CARD[0] + 0.6))) * 20}px)`;
  $('cardRule').style.transform = `scaleX(${easeOut(range(t, CARD[0] + 0.1, CARD[0] + 0.8))})`;
  // map labels
  for (const [id, key, t0, t1, len] of MAPS) { const el = $(id), P = pins[key]; const op = P && P.z < 1 && P.vis !== false ? win(t, t0, t1, 0.3, 0.3) : 0; el.style.opacity = op; if (!op) continue;
    const k = easeOut(range(t, t0, t0 + 0.45)); el.style.left = P.x + 'px'; el.style.top = P.y + 'px'; const pin = el.querySelector('.pin'); if (pin) { pin.style.top = -(len * k) + 'px'; pin.style.height = (len * k) + 'px'; }
    // labels without a pin keep clear of the top-left counter while it is on screen (pushed down smoothly as they near it)
    let ty = len ? -(len + 70) : -26; const cx = clamp(P.x, 240, 840);
    if (!len && COUNTERS.some(c => t >= c[0] - 0.3 && t < c[1] + 0.3)) { const w = clamp((720 - cx) / 80); ty += Math.max(0, 610 - (P.y + ty)) * w; }
    const tx = el.querySelector('.tx'); tx.style.left = (-210 + cx - P.x) + 'px'; tx.style.top = ty + 'px'; tx.style.transform = `scale(${0.85 + 0.15 * k})`; }
  for (const [id, key, t0, t1, lab] of XS) { const el = $(id), P = pins[key]; const op = P && P.z < 1 ? win(t, t0, t1, 0.12, 0.3) : 0; el.style.opacity = op; if (!op) continue;
    let x = P.x, y = P.y, sc = 1; if (lab) { const bg = $(lab).querySelector('.bg'); x = clamp(P.x, 240, 840) - bg.offsetWidth / 2 - 34; y = P.y - 26 + bg.offsetHeight / 2; sc = 0.5; }
    el.style.left = x + 'px'; el.style.top = y + 'px'; el.style.transform = `translate(-50%,-50%) scale(${sc * (0.6 + 0.4 * easeOut(range(t, t0, t0 + 0.2)))}) rotate(${-8 + 8 * easeOut(range(t, t0, t0 + 0.2))}deg)`; }
  // '28 years'
  { const b = $('big'); b.style.opacity = win(t, BIG[0], BIG[1], 0.25, 0.35); b.style.transform = `translateX(-50%) scale(${0.86 + 0.14 * easeOut(range(t, BIG[0], BIG[0] + 0.4))})`; }
  // lightning flash
  $('flash').style.opacity = FLASHES.reduce((m, f) => Math.max(m, 0.5 * Math.max(0, 1 - Math.abs(t - f - 0.03) / 0.1) + 0.25 * Math.max(0, 1 - Math.abs(t - f - 0.25) / 0.07)), 0);
  // end card
  const en = $('end'); en.style.opacity = win(t, END[0], END[1] + 1, 0.6, 0.1); $('black').style.opacity = ease(range(t, BLACK[0], BLACK[1])); en.style.transform = `translateY(${(1 - easeOut(range(t, END[0], END[0] + 0.7))) * 22}px)`;
}

export function overlayEvents() {
  const ev = [];
  ev.push({ t: TITLE[0], kind: 'title' });
  HEADER.forEach((h, i) => { if (i === 0 || h[2] !== HEADER[i - 1][2]) ev.push({ t: h[0], kind: 'hdr' }); });
  // counter ticks follow the eased count: one tick per step of the shown number
  for (const C of COUNTERS) { const n = 12; for (let s = 1; s <= n; s++) ev.push({ t: C[5] + (C[6] - C[5]) * (1 - Math.cbrt(1 - s / n)), kind: 'tick', soft: s < n ? 1 : 0 }); }
  for (const c of CHIPS) if (c[2]) ev.push({ t: c[0], kind: 'chip' });
  ev.push({ t: CARD[0], kind: 'card' });
  for (const [, , t0] of XS) ev.push({ t: t0, kind: 'cross' });
  ev.push({ t: BIG[0], kind: 'big' });
  ev.push({ t: END[0], kind: 'end' });
  return ev.sort((a, b) => a.t - b.t);
}

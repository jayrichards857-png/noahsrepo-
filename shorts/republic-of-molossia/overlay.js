// On-screen graphics for The Republic of Molossia, after the reference POV clips: a day-and-clock header at the top, a counter top-left, a title card,
// italic serif captions that build word by word with keywords in red, fact chips, map labels, the title reveal and an
// end card. Pure function of t. overlayEvents() lists the moments that get a sound.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const win = (t, a, b, fi = 0.35, fo = 0.35) => ease(range(t, a, a + fi)) * (1 - ease(range(t, b - fo, b)));

// ---- schedules ----
export const TITLE = [0.25, 3.6];
// [t0, t1, small caps line, big line (a string, or ['list', [names], t0, t1] stepping through names)]
const HEADER = [
  [13.8, 18.2, 'Near Dayton · Nevada', 'The high desert'],
  [33.3, 36.3, 'Berlin · Germany', '3 October 1990'],
  [36.35, 38.7, 'U.S. Army · West Germany', '1983'],
];
const HDR_ON = [[13.8, 18.15], [33.3, 36.25], [36.35, 38.65]];
// counter: [t0, t1, label, from, to, count t0 (or a list of step times), count t1, unit, sub (or a list per step), decimals]
const COUNTERS = [
  [21.05, 26.8, 'Its very own', 0, 5, [21.58, 22.38, 23.18, 24.08, 25.62], 0, '', ['flag', 'currency', 'passports', 'government', 'national holidays']],
  [29.6, 38.7, 'At war with East Germany', 0, 43, 31.5, 33.0, 'years', 'since 1983 · and counting'],
  [39.0, 43.25, 'UN members that recognize it', 0, 0, 39.1, 39.3, '', 'out of 193'],
];
const CHIPS = [
  [9.7, 12.4, 'Kevin Baugh · the self-styled President'],
  [15.0, 18.1, 'Dreamed up in 1977 · on this land since 1998'],
  [18.6, 20.95, 'In real life: a retired U.S. Army sergeant'],
  [22.45, 23.95, 'The valora: “backed by cookie dough”'],
  [24.75, 26.8, 'Founder’s Day: a speech, a tour, a barbecue'],
  [34.95, 36.3, 'East Germany ceased to exist'],
  [36.6, 38.7, 'He blames East Germany for sleepless drills'],
  [39.4, 41.35, 'No UN member state recognizes it'],
  [41.5, 43.25, 'He pays county tax and calls it “foreign aid”'],
  [43.55, 45.15, 'Tours by appointment, April – October'],
  [45.25, 46.8, 'Banned there: onions, spinach and catfish'],
];
// map labels pinned to points: [element id, key in pins, t0, t1, pin length px]
const MAPS = [
  ['mMol', 'mol', 14.3, 18.2, 120],
];
// insets: [element id, t0, t1]; the war map's arc draws on between ARC[0] and ARC[1]
export const INSETS = [['inset', 14.05, 18.1], ['inset2', 29.6, 33.25]];
const ARC = [30.2, 31.95];
export const BIG = [48.9, 51.65];
const END = [51.8, 53.6], BLACK = [53.05, 53.55];
export const FLASHES = [];
export const PAST = [36.35, 38.75];
let CAPS = [];
export function setCaptions(c) { CAPS = c; }
function bigAt(spec, t) { if (typeof spec === 'string') return spec; const [kind, a, b, t0, t1] = spec; if (kind === 'list') { const k = Math.min(a.length - 1, Math.floor(range(t, b, t0) * a.length)); return a[k]; } const v = Math.round(a + (b - a) * range(t, t0, t1));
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
    if (C) { ctr.style.opacity = win(t, C[0], C[1], 0.3, 0.3); $('ctrL').textContent = C[2]; const steps = Array.isArray(C[5]) ? C[5].filter(x => t >= x).length : -1;
      const v = steps >= 0 ? C[3] + steps : C[3] + (C[4] - C[3]) * easeOut(range(t, C[5], C[6])); $('ctrN').innerHTML = (C[9] ? v.toFixed(C[9]) : fmt(Math.min(v, C[4]))) + (C[7] ? `<span class="u">${C[7]}</span>` : '');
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
  // the inset maps (Nevada; Molossia and East Germany, with the arc of the 'war' drawing on)
  for (const [id, a, b] of INSETS) { const m = $(id); m.style.opacity = win(t, a, b, 0.35, 0.3); m.style.transform = `translateY(${(1 - easeOut(range(t, a, a + 0.5))) * 18}px)`; }
  { const arc = document.getElementById('warArc'); if (arc) arc.setAttribute('stroke-dashoffset', String(1 - easeOut(range(t, ARC[0], ARC[1])))); }
  // the title reveal
  { const b = $('big'); b.style.opacity = win(t, BIG[0], BIG[1], 0.35, 0.4); b.style.transform = `scale(${0.94 + 0.06 * easeOut(range(t, BIG[0], BIG[0] + 0.6))})`;
    $('bigB').style.opacity = ease(range(t, BIG[0], BIG[0] + 0.4));  }
  // flashes
  $('flash').style.opacity = FLASHES.reduce((m, [f, s]) => Math.max(m, s * (t < f ? Math.max(0, 1 - (f - t) / 0.03) : Math.exp(-(t - f) / (0.12 + 0.25 * s)))), 0);
  // flashback grade: stronger sepia while we are in 1983
  { const k = Math.max(0, Math.min(1, (t - PAST[0]) / 0.3)) * (1 - Math.max(0, Math.min(1, (t - PAST[1]) / 0.3))); $('sepia').style.background = `rgba(120,84,40,${0.12 + 0.3 * k})`; $('warm').style.opacity = 1 + 0.4 * k; }
  // end card
  const en = $('end'); en.style.opacity = win(t, END[0], END[1] + 1, 0.6, 0.1); $('black').style.opacity = ease(range(t, BLACK[0], BLACK[1])); en.style.transform = `translateY(${(1 - easeOut(range(t, END[0], END[0] + 0.7))) * 22}px)`;
}

export function overlayEvents() {
  const ev = [];
  ev.push({ t: TITLE[0], kind: 'title' });
  HEADER.forEach((h, i) => { if (i === 0 || h[2] !== HEADER[i - 1][2] || h[0] !== HEADER[i - 1][1]) ev.push({ t: h[0], kind: 'hdr' }); });
  for (const C of COUNTERS) { if (Array.isArray(C[5])) { C[5].forEach(x => ev.push({ t: x, kind: 'tick', soft: 0 })); continue; } const n = Math.min(10, Math.max(1, Math.round(C[4] - C[3]))); for (let s = 1; s <= n; s++) ev.push({ t: C[5] + (C[6] - C[5]) * (1 - Math.cbrt(1 - s / n)), kind: 'tick', soft: s < n ? 1 : 0 }); }
  ev.push({ t: ARC[0], kind: 'arc' }); for (const [, a] of INSETS) ev.push({ t: a, kind: 'inset' });
  for (const c of CHIPS) if (c[2]) ev.push({ t: c[0], kind: 'chip' });
  ev.push({ t: BIG[0], kind: 'big' });
  ev.push({ t: END[0], kind: 'end' });
  return ev.sort((a, b) => a.t - b.t);
}

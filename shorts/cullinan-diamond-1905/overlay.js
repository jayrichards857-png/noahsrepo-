// On-screen graphics for the Cullinan Diamond Short, after the reference POV clips: a place-and-date header, a counter top-left, a title card,
// italic serif captions that build word by word with keywords in red, fact chips, pin labels and an end card. Pure function of t.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const win = (t, a, b, fi = 0.35, fo = 0.35) => ease(range(t, a, a + fi)) * (1 - ease(range(t, b - fo, b)));

// ---- schedules ----
export const TITLE = [0.02, 2.5];
const HEADER = [[4.7, 7.12, 'Premier Mine, Transvaal', 'January 26, 1905'], [21.15, 23.05, 'Behind closed doors', 'April 1905'], [24.68, 26.1, 'Cape Town', 'April 1905'], [35.44, 36.42, 'London', '1905'], [39.4, 41.55, 'Sandringham, England', 'November 9, 1907'], [41.66, 42.96, 'Amsterdam', 'February 10, 1908'], [46.0, 48.0, 'The Tower of London', 'Today']];
const HDR_ON = HEADER.map(h => [h[0] + 0.03, h[1] - 0.03]);
// counter: [t0, t1, label, from, to, count t0 (or a list of step times), count t1, unit, sub, decimals, prefix, eased]
const COUNTERS = [[10.8, 14.05, 'Weight', 0, 3106, 11.4, 13.1, 'carats', 'about 621 grams, or 1.4 pounds', 0, '', 1], [19.42, 21.0, 'Cape Town to England', 0, 6000, 19.5, 20.8, 'sea miles', 'roughly, by mail ship', 0, '', 1], [36.6, 39.25, 'Paid by the Transvaal', 0, 150000, 36.85, 38.75, '', 'council vote: 42 for, 19 against', 0, '£', 1], [44.28, 45.86, 'Great Star of Africa', 0, 530, 44.35, 45.1, 'carats', 'the largest of the nine', 0, '', 1]];
const CHIPS = [
  [5.2, 7.1, 'Wells ran the surface works'],
  [16.7, 17.8, 'About 9,000 people came to see it'],
  [23.25, 24.55, 'A stand-in, for all to see'],
  [28.6, 30.0, "Locked in the captain's safe"],
  [32.1, 33.5, 'A plain box, by registered post'],
  [43.1, 44.15, 'Nine great stones, 96 small ones'],
];
const MAPS = [['mP', 'mine', 9.5, 10.6, 0, -104], ['lO', 'one', 14.3, 15.7, 0, -92], ['lE', 'exc', 14.75, 15.75, 0, -64], ['lC', 'cul', 15.2, 15.95, 0, -52], ['aC', 'ct', 19.45, 20.9, -1, 44], ['aE', 'eng', 20.4, 20.9, 1, -20]];
const END = [48.15, 50.6], BLACK = [50.22, 50.56];
// where a picture needs its middle, the words sit lower
const CAPY = [[0, 50.6, 1530]];
let CAPS = [];
export function setCaptions(c) { CAPS = c; }
function bigAt(spec, t) { if (typeof spec === 'string') return spec; const [kind, a, b, t0, t1] = spec; if (kind === 'list') { const k = Math.min(a.length - 1, Math.floor(range(t, b, t0) * a.length)); return a[k]; } const v = Math.round(a + (b - a) * range(t, t0, t1));
  if (kind === 'year') return String(v); if (kind === 'clock') { const h = Math.floor(v / 60), m = v % 60; return `${h}:${String(m).padStart(2, '0')} am`; } return String(v); }
const fmt = (n, big) => big ? Math.round(n).toLocaleString('en-US') : String(Math.round(n));

const FLASH = [[25.12, 0.34, 0.3], [42.2, 0.5, 0.35]];
const capEls = [];
// the photograph: the picture is cropped to a mounted, toned print on an album page
const PHOTO = [99, 100];
export function initOverlay() {
  const gc = $('grain'), gg = gc.getContext('2d');
  const tiles = Array.from({ length: 6 }, (_, k) => { const im = gg.createImageData(270, 480); let s = 99 + k * 7919; for (let i = 0; i < im.data.length; i += 4) { s = (s * 16807) % 2147483647; const v = (s / 2147483647) * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } return im; });
  initOverlay.grain = f => gg.putImageData(tiles[f % tiles.length], 0, 0);
  const cap = $('cap');
  CAPS.forEach(c => { const d = document.createElement('div'); d.style.display = 'none'; d.innerHTML = c.words.map(w => `<span class="w${w.k ? ' k' : ''}">${w.w}</span>`).join(' '); cap.appendChild(d); capEls.push(d); });
}

export function updateOverlay(t, pins = {}) {
  initOverlay.grain && initOverlay.grain(Math.round(t * 30));
  { const on = t >= PHOTO[0] && t < PHOTO[1], g = document.querySelector('#stage > canvas:not(.layer)') || document.querySelector('#stage > canvas'), k = easeOut(range(t, PHOTO[0], PHOTO[0] + 0.4)); $('album').style.opacity = on ? 1 : 0; $('mount').style.opacity = on ? 1 : 0; for (const id of ['warm', 'sepia']) $(id).style.opacity = on ? 0 : 1;
    if (g) { g.style.clipPath = on ? 'inset(610px 70px 590px 70px)' : ''; g.style.filter = on ? `sepia(0.92) saturate(${0.75}) contrast(${1.12}) brightness(${0.84 + 0.6 * (1 - range(t, PHOTO[0], PHOTO[0] + 0.55))})` : ''; const tr = on ? `rotate(${-1.6 * k}deg) scale(${1.06 - 0.06 * k})` : ''; g.style.transform = tr; $('mount').style.transform = tr; g.style.zIndex = ''; } }
  $('flash').style.opacity = FLASH.reduce((m, [a, p, d]) => Math.max(m, t < a ? 0 : p * range(t, a, a + 0.06) * (1 - ease(range(t, a + 0.06, a + 0.06 + d)))), 0);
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
      const v = steps >= 0 ? C[3] + steps : C[3] + (C[4] - C[3]) * (C[11] ? ease : easeOut)(range(t, C[5], C[6])); $('ctrN').innerHTML = (C[10] || '') + (C[9] ? v.toFixed(C[9]) : fmt(v, Math.max(C[3], C[4]) >= 1000)) + (C[7] ? `<span class="u">${C[7] === 'days' && v === 1 ? 'day' : C[7]}</span>` : '');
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
  for (const [id, key, t0, t1, side, dy] of MAPS) { const el = $(id), P = pins[key]; const op = P && P.vis !== false ? win(t, t0, t1 + 0.3, 0.14, 0.2) : 0; el.style.opacity = op; if (!op) continue; el.style.left = (side === 0 ? clamp(P.x, id === 'lO' ? 120 : 240, id === 'lC' ? 930 : 840) : clamp(P.x + side * 26, 90, 990)) + 'px'; el.style.top = (id === 'aB' ? Math.min(P.y + dy, 1400) : P.y + (dy || 46)) + 'px'; el.style.transform = `translate(${side < 0 ? '-100%' : side ? '0' : '-50%'}, -50%) scale(${0.8 + 0.2 * easeOut(range(t, t0, t0 + 0.22))})`; el.style.transformOrigin = side < 0 ? '100% 50%' : side ? '0 50%' : '50% 50%'; }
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

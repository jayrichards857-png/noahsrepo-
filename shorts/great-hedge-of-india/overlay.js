// On-screen graphics for the Great Hedge of India Short, after the reference POV clips: a place-and-date header, a counter top-left, a title card,
// italic serif captions that build word by word with keywords in red, fact chips, pin labels and an end card. Pure function of t.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const win = (t, a, b, fi = 0.35, fo = 0.35) => ease(range(t, a, a + fi)) * (1 - ease(range(t, b - fo, b)));

// ---- schedules ----
export const TITLE = [0.02, 2.3];
const HEADER = [[2.48, 4.1, 'India, 1870s', 'The Inland Customs Line'], [8.68, 10.7, 'North-West Provinces, 1869', 'The customs office'], [10.86, 12.98, 'Sambhar Lake, Rajputana', 'Salt country'], [15.33, 17.75, 'First live hedge trials', '1869'], [29.05, 30.6, 'The night shift', 'Patrolled around the clock'], [32.82, 34.18, 'A gate in the line', 'Every bundle checked'], [40.8, 42.88, 'The line is given up', 'April 1, 1879'], [43.02, 44.1, 'Etawah district, 1998', 'All that is left: a low bank']];
const HDR_ON = HEADER.map(h => [h[0] + 0.03, h[1] - 0.03]);
// counter: [t0, t1, label, from, to, count t0 (or a list of step times), count t1, unit, sub, decimals, prefix, eased]
const COUNTERS = [[22.05, 24.85, 'The customs line', 0, 4000, 22.2, 24.4, 'km', 'about as far as London to Constantinople', 0, '', 1], [27.28, 28.92, 'Men on the line, 1872', 0, 14188, 27.3, 28.2, '', 'the peak, as recorded', 0, '', 1], [37.28, 38.9, 'Upkeep, 1869 to 1870', 0, 1620000, 37.35, 38.55, 'rupees', 'in a single year', 0, '', 1]];
const CHIPS = [
  [5.42, 6.3, 'No army. Just a farmer and his donkey.'],
  [7.75, 8.55, 'Bengal: 3¼ rupees tax per maund (37 kg)'],
  [13.75, 15.2, 'Outside the line: less than a third of that'],
  [25.0, 27.1, 'The live hedge itself: at least 1,300 km'],
  [35.5, 37.1, 'Inside the line, people ate about half the salt'],
  [39.1, 40.65, 'Fire, storms, white ants and rats ate at it too'],
];
const MAPS = [['mE', 'eastP', 14.0, 14.95, 0, -96], ['mW', 'westP', 13.45, 14.95, 0, -72], ['p0', 'p0', 17.9, 18.12, 0, -40], ['p1', 'p1', 18.4, 18.64, 0, -40], ['p2', 'p2', 18.9, 19.12, 0, -40], ['p3', 'p3', 19.3, 19.56, 0, -40], ['rH', 'rH', 19.95, 21.6, 0, -40], ['rT', 'rT', 20.1, 21.6, 0, -40], ['rW', 'rW', 20.62, 21.6, 0, -40], ['rR', 'rR', 20.95, 21.6, 0, 0], ['lA', 'lA', 22.1, 22.75, 1, -10], ['lZ', 'lZ', 24.3, 24.6, 0, -56]];
const END = [44.0, 45.6], BLACK = [45.24, 45.56];
// where a picture needs its middle, the words sit lower
const CAPY = [[0, 45.6, 1530]];
let CAPS = [];
export function setCaptions(c) { CAPS = c; }
function bigAt(spec, t) { if (typeof spec === 'string') return spec; const [kind, a, b, t0, t1] = spec; if (kind === 'list') { const k = Math.min(a.length - 1, Math.floor(range(t, b, t0) * a.length)); return a[k]; } const v = Math.round(a + (b - a) * range(t, t0, t1));
  if (kind === 'year') return String(v); if (kind === 'clock') { const h = Math.floor(v / 60), m = v % 60; return `${h}:${String(m).padStart(2, '0')} am`; } return String(v); }
const fmt = (n, big) => big ? Math.round(n).toLocaleString('en-US') : String(Math.round(n));

const FLASH = [[39.4, 0.32, 0.22]];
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
  { const on = t >= 5.2 && t < 6.32, k = on ? easeOut(range(t, 5.2, 5.42)) : 0; $('scope').style.opacity = on ? 1 : 0; if (on) $('scope').style.background = `radial-gradient(circle at 50% 44%, rgba(0,0,0,0) ${Math.round(300 + 190 * k)}px, rgba(12,8,5,0.55) ${Math.round(312 + 196 * k)}px, #0a0705 ${Math.round(330 + 200 * k)}px)`; }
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
  for (const [id, key, t0, t1, side, dy] of MAPS) { const el = $(id), P = pins[key]; const op = P && P.vis !== false ? win(t, t0, t1 + 0.3, 0.14, 0.2) : 0; el.style.opacity = op; if (!op) continue; el.style.left = (side === 0 ? clamp(P.x, 190, 890) : clamp(P.x + side * 26, 90, 990)) + 'px'; el.style.top = Math.min(P.y + (dy || 46), 1400) + 'px'; el.style.transform = `translate(${side < 0 ? '-100%' : side ? '0' : '-50%'}, -50%) scale(${0.8 + 0.2 * easeOut(range(t, t0, t0 + 0.22))})`; el.style.transformOrigin = side < 0 ? '100% 50%' : side ? '0 50%' : '50% 50%'; }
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

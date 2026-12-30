// On-screen graphics for the Great Stork Derby Short, after the reference POV clips: a place-and-date header, a counter top-left, a title card,
// italic serif captions that build word by word with keywords in red, fact chips, pin labels and an end card. Pure function of t.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const win = (t, a, b, fi = 0.35, fo = 0.35) => ease(range(t, a, a + fi)) * (1 - ease(range(t, b - fo, b)));

// ---- schedules ----
export const TITLE = [0.02, 2.95];
const HEADER = [[8.44, 10.2, 'Toronto', '1926'], [10.32, 11.96, 'Lawyer and financier', 'Charles Vance Millar'], [12.1, 13.5, 'Died', '31 October 1926'], [21.52, 23.9, 'Toronto', 'December 1926'], [27.2, 28.38, 'The years pass', ['list', ['1927', '1928', '1929', '1930', '1931', '1932', '1933', '1934', '1935'], 27.24, 28.2]], [34.06, 36.16, 'Ten years are up', '31 October 1936'], [42.44, 44.96, 'Settled by the courts', '1938']];
const HDR_ON = [[8.47, 10.16], [10.35, 11.93], [12.13, 13.5], [21.55, 23.86], [27.2, 28.38], [34.1, 36.12], [42.48, 44.92]];
// counter: [t0, t1, label, from, to, count t0 (or a list of step times), count t1, unit, sub, decimals, prefix, eased (2 = steady)]
const COUNTERS = [[3.22, 5.5, 'Babies next door', 1, 9, [3.18, 3.45, 3.72, 3.99, 4.26, 4.53, 4.8, 5.12], 0, '', 'and counting', 0, '', 0], [6.62, 8.3, 'The fortune', 0, 500000, 6.7, 7.7, '', 'about, by the final award', 0, '$', 1], [18.06, 19.9, 'Registered births', 0, 2, [18.42, 19.3], 0, '', 'only official ones counted', 0, '', 0]];
const CHIPS = [
  [14.2, 15.9, '“Necessarily uncommon and capricious”'],
  [25.7, 27.05, 'The Toronto Daily Star followed it most closely'],
  [28.6, 30.3, 'Eleven families competed'],
  [36.95, 38.26, 'Seven other families were ruled out'],
  [43.95, 44.98, 'More than $100,000 each'],
  [46.2, 47.36, 'Said to be his favourite prank'],
  [48.5, 49.98, 'A newspaper lunch for leading families, 1936'],
];
const MAPS = [['toronto', 'toronto', 32.2, 33.7, 1, 34], ['montreal', 'montreal', 32.36, 33.7, -1, -30], ['winnipeg', 'winnipeg', 32.6, 33.7, 0, -40], ['vancouver', 'vancouver', 32.96, 33.7, 1, -46], ['halifax', 'halifax', 32.5, 33.7, 0, -48], ['n0', 'n0', 40.3, 42.1, 0, -10], ['n1', 'n1', 40.45, 42.1, 0, -10], ['n2', 'n2', 40.6, 42.1, 0, -10], ['n3', 'n3', 40.75, 42.1, 0, -10]];
const END = [52.3, 54.8], BLACK = [54.48, 54.77];
// where a picture needs its middle, the words sit lower
const CAPY = [[0, 60, 1530]];
let CAPS = [];
export function setCaptions(c) { CAPS = c; }
function bigAt(spec, t) { if (typeof spec === 'string') return spec; const [kind, a, b, t0, t1] = spec; if (kind === 'list') { const k = Math.min(a.length - 1, Math.floor(range(t, b, t0) * a.length)); return a[k]; } const v = Math.round(a + (b - a) * range(t, t0, t1));
  if (kind === 'year') return String(v); if (kind === 'clock') { const h = Math.floor(v / 60), m = v % 60; return `${h}:${String(m).padStart(2, '0')} am`; } return String(v); }
const fmt = (n, big) => big ? Math.round(n).toLocaleString('en-US') : String(Math.round(n));

const FLASH = [[48.3, 0.85, 0.45]];
const capEls = [];
// the photograph: the picture is cropped to a mounted, toned print on an album page
const PHOTO = [48.36, 50.04];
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
      const v = steps >= 0 ? C[3] + steps : C[3] + (C[4] - C[3]) * (C[11] === 2 ? x => x : C[11] ? ease : easeOut)(range(t, C[5], C[6])); $('ctrN').innerHTML = (C[10] || '') + (C[9] ? v.toFixed(C[9]) : fmt(v, Math.max(C[3], C[4]) >= 1000)) + (C[7] ? `<span class="u">${Math.round(v) === 1 && /s$/.test(C[7]) ? C[7].slice(0, -1) : C[7]}</span>` : '');
      $('ctrS').textContent = Array.isArray(C[8]) ? C[8].slice(0, Math.max(1, steps)).join(' · ') : C[8]; if (Array.isArray(C[8]) && steps < 1) $('ctrS').textContent = '…';
      $('ctrR').style.transform = `scaleX(${C[4] === C[3] ? 0 : v / Math.max(C[3], C[4]) * 0.97 + 0.03})`; } else ctr.style.opacity = 0; }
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

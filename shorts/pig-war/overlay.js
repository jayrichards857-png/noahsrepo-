// On-screen graphics for The Pig War, after the reference POV clips: a day-and-clock header at the top, a counter top-left, a title card,
// italic serif captions that build word by word with keywords in red, fact chips, map labels, the title reveal and an
// end card. Pure function of t. overlayEvents() lists the moments that get a sound.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const win = (t, a, b, fi = 0.35, fo = 0.35) => ease(range(t, a, a + fi)) * (1 - ease(range(t, b - fo, b)));

// ---- schedules ----
export const TITLE = [0.3, 2.85];
// [t0, t1, small caps line, big line]
const HEADER = [
  [5.4, 9.4, 'Wednesday · 15 June 1859', 'San Juan Island'],
  [21.6, 23.5, 'Wednesday · 27 July 1859', 'Griffin Bay'],
  [35.3, 38.95, 'Joint occupation', '1860 – 1872'],
  [39.0, 41.3, 'Monday · 21 October 1872', 'Berlin'],
];
const HDR_ON = [[5.4, 9.35], [21.6, 23.45], [35.3, 38.9], [39.0, 41.25]];
// counter: [t0, t1, label, from, to, count t0, count t1, unit, sub]
const COUNTERS = [
  [21.85, 23.45, "Captain Pickett's company", 0, 64, 21.95, 22.9, 'soldiers', '9th US Infantry'],
  [26.1, 28.6, 'By 31 August 1859', 0, 461, 26.2, 27.4, 'Americans', 'dug in with 14 cannon'],
  [32.95, 35.15, 'Shots fired', 0, 0, 33.0, 33.1, '', 'between the two armies, 1859 – 1872'],
  [45.85, 46.8, 'Casualties', 0, 1, 45.9, 46.05, '', 'one pig'],
];
const CHIPS = [
  [6.3, 9.35, 'Lyman Cutlar, an American settler'],
  [11.35, 12.95, "It belonged to the Hudson's Bay Company"],
  [13.2, 14.95, 'Cutlar offered $10 · the company wanted $100'],
  [18.5, 21.5, "An 1846 treaty didn't say which channel"],
  [23.75, 25.9, 'Royal Navy frigates under Captain Hornby'],
  [28.9, 31.4, 'Admiral Baynes refused a “war over a pig”'],
  [35.9, 38.9, 'Both sides kept a camp on the island'],
  [39.4, 41.25, 'Kaiser Wilhelm I of Germany settled it'],
  [41.6, 43.15, 'The Royal Marines left in November 1872'],
];
// map labels pinned to points: [element id, key in pins, t0, t1, pin length px]
const MAPS = [
  ['mUS', 'usflag', 3.25, 5.35, 70], ['mGB', 'ship', 4.3, 5.35, 70],
  ['mVan', 'vanisle', 15.3, 21.55, 0], ['mWash', 'wash', 15.9, 21.55, 0], ['mSJ', 'sanjuan', 16.8, 21.55, 80],
  ['mHaro', 'haro', 18.6, 21.55, 0], ['mRos', 'rosario', 19.5, 21.55, 0],
  ['mSJ2', 'sanjuan2', 41.5, 43.15, 90],
];
export const BIG = [999, 1000];
const END = [46.75, 48.6], BLACK = [47.9, 48.55];
export const FLASHES = [[10.26, 0.22]];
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
  for (const C of COUNTERS) { const n = Math.min(10, Math.max(1, Math.round(C[4] - C[3]))); for (let s = 1; s <= n; s++) ev.push({ t: C[5] + (C[6] - C[5]) * (1 - Math.cbrt(1 - s / n)), kind: 'tick', soft: s < n ? 1 : 0 }); }
  for (const c of CHIPS) if (c[2]) ev.push({ t: c[0], kind: 'chip' });
  ev.push({ t: BIG[0], kind: 'big' });
  ev.push({ t: END[0], kind: 'end' });
  return ev.sort((a, b) => a.t - b.t);
}

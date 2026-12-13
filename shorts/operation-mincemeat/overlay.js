// On-screen graphics, after the reference POV style: small caps over a big line at the top, a countdown top-left,
// a serif title with one red word, italic captions with red keywords, a name card, and labels pinned to the map.
// Pure function of t. overlayEvents() lists the moments that get a sound.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const win = (t, a, b, fi = 0.35, fo = 0.35) => ease(range(t, a, a + fi)) * (1 - ease(range(t, b - fo, b)));

// ---- schedules ----
export const TITLE = [0.25, 4.1];
// [t0, t1, small caps line, big line]   big line: a string, or ['clock', from-minutes, to-minutes, a, b], or ['year', from, to, a, b]
const HEADER = [
  [0.2, 4.45, 'January · London', '1943'],
  [4.45, 10.5, 'February · London', '1943'],
  [10.5, 22.4, 'April · London', '1943'],
  [22.4, 25.2, '30 April · off Huelva, Spain', ['clock', 4 * 60 + 15, 9 * 60 + 30, 22.6, 24.5]],
  [25.2, 27.85, 'May · Madrid', '1943'],
  [27.85, 32.65, '12 May · German high command', '1943'],
  [32.65, 35.85, '10 July · Sicily', '1943'],
  [35.85, 43.0, 'Huelva, Spain', ['year', 1943, 2026, 36.0, 37.0]],
];
// days until the landings in Sicily (10 July 1943), from the dates in the header: 24 Jan, 4 Feb, 19 Apr, 30 Apr, 12 May, 10 Jul
const DAYS = [[0, 167], [4.6, 167], [5.4, 156], [10.6, 156], [11.5, 82], [22.6, 82], [24.5, 71], [25.4, 71], [27.9, 59], [32.8, 59], [33.7, 0]];
const CTR = [0.2, 35.85];
export const CARD = [13.55, 15.45];
const CHIPS = [[11.0, 13.4, 'His pockets: love letters, a ring receipt, a bank overdraft'], [16.0, 18.55, 'A real general wrote the letter, to fool the enemy'],
  [22.9, 25.15, 'Slipped into the sea from a submarine before dawn'], [25.6, 27.8, 'Secretly opened and copied for German intelligence'],
  [29.4, 32.55, 'A panzer division was even sent from France to Greece'], [36.5, 39.9, 'His real name was added to the grave in the 1990s']];
export const FLASH = 26.62;
const END = [40.45, 43.0];
const MAPS = [['mapG', 'greece', 20.4, 22.4, 120], ['mapS', 'sicily', 21.3, 22.4, 170], ['mapSa', 'sard', 30.55, 32.65, 120], ['mapGr', 'greece2', 31.05, 32.65, 150]]; // [element, scene anchor, t0, t1, pin length]

let CAPS = [];
export function setCaptions(c) { CAPS = c; }
const pad = n => String(n).padStart(2, '0');
function bigAt(spec, t) {
  if (typeof spec === 'string') return spec;
  const [kind, a, b, t0, t1] = spec; const k = ease(range(t, t0, t1));
  if (kind === 'clock') { const m = Math.round(a + (b - a) * k); return `${pad(Math.floor(m / 60))}:${pad(m % 60)}`; }
  return String(Math.round(a + (b - a) * k));
}
function daysAt(t) { let i = 0; while (i < DAYS.length - 1 && t >= DAYS[i + 1][0]) i++; const [t0, a] = DAYS[i], [t1, b] = DAYS[Math.min(DAYS.length - 1, i + 1)]; if (i === DAYS.length - 1 || a === b) return a; return Math.round(a + (b - a) * ease(range(t, t0, t1))); }

const capEls = [];
export function initOverlay() {
  const gc = $('grain'), gg = gc.getContext('2d');
  const tiles = Array.from({ length: 6 }, (_, k) => { const im = gg.createImageData(270, 480); let s = 99 + k * 7919; for (let i = 0; i < im.data.length; i += 4) { s = (s * 16807) % 2147483647; const v = (s / 2147483647) * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } return im; });
  initOverlay.grain = f => gg.putImageData(tiles[f % tiles.length], 0, 0);
  const cap = $('cap');
  CAPS.forEach((c, i) => { const d = document.createElement('div'); d.style.display = 'none'; d.innerHTML = c.words.map(w => `<span class="w${w.k ? ' k' : ''}">${w.w}</span>`).join(' '); cap.appendChild(d); capEls.push(d); });
}

export function updateOverlay(t, pins = {}) {
  initOverlay.grain && initOverlay.grain(Math.round(t * 30));
  // header
  const H = HEADER.find(h => t >= h[0] && t < h[1]); const hdr = $('hdr');
  hdr.style.opacity = H ? range(t, 0.2, 0.55) : 0;
  if (H) { $('hdrA').textContent = H[2]; $('hdrB').textContent = bigAt(H[3], t); }
  // title
  const ti = $('title'); const tk = win(t, TITLE[0], TITLE[1], 0.4, 0.4); ti.style.opacity = tk; ti.style.transform = `translateY(${(1 - easeOut(range(t, TITLE[0], TITLE[0] + 0.6))) * 24}px)`;
  // countdown
  { const ctr = $('ctr'); const op = win(t, CTR[0], CTR[1], 0.35, 0.4) * (1 - win(t, CARD[0] - 0.15, CARD[1] + 0.1, 0.3, 0.3)); ctr.style.opacity = op; const d = daysAt(t); $('ctrN').innerHTML = `${d}<span class="u">${d === 1 ? 'day' : 'days'}</span>`;
    const moving = DAYS.some((k, i) => i > 0 && k[1] !== DAYS[i - 1][1] && t > DAYS[i - 1][0] && t < k[0]); $('ctrN').style.color = d === 0 ? 'var(--red)' : ''; $('ctrR').style.transform = `scaleX(${easeOut(range(t, CTR[0], CTR[0] + 0.6))})`;
    $('ctrS').textContent = d === 0 ? 'the landings begin' : 'until the real invasion'; }
  // captions: words appear as they are spoken
  const ci = CAPS.findIndex(c => t >= c.s && t < c.e);
  capEls.forEach((d, i) => { d.style.display = i === ci ? 'block' : 'none'; });
  if (ci >= 0) { const c = CAPS[ci]; const ws = capEls[ci].children; const fade = 1 - range(t, c.e - 0.12, c.e);
    c.words.forEach((w, j) => { const k = easeOut(range(t, w.s - 0.08, w.s + 0.1)); ws[j].style.opacity = k * fade; ws[j].style.transform = `translateY(${(1 - k) * 10}px)`; }); }
  $('cap').style.opacity = t > END[0] - 0.1 ? 0 : 1;
  // fact chip
  const ch = CHIPS.find(c => t >= c[0] && t < c[1]); const chip = $('chip');
  if (ch) { chip.innerHTML = `<b>—</b>${ch[2]}`; chip.style.opacity = win(t, ch[0], ch[1], 0.35, 0.35); chip.style.transform = `translateY(${(1 - easeOut(range(t, ch[0], ch[0] + 0.5))) * 14}px)`; } else chip.style.opacity = 0;
  // name card
  const cd = $('card'); cd.style.opacity = win(t, CARD[0], CARD[1], 0.4, 0.35); cd.style.transform = `translateY(${(1 - easeOut(range(t, CARD[0], CARD[0] + 0.6))) * 20}px)`;
  // map pins
  for (const [id, key, t0, t1, len] of MAPS) { const el = $(id), P = pins[key]; const op = P && P.z < 1 ? win(t, t0, t1, 0.3, 0.35) : 0; el.style.opacity = op; if (!op) continue;
    const k = easeOut(range(t, t0, t0 + 0.5)); el.style.left = P.x + 'px'; el.style.top = P.y + 'px'; const pin = el.querySelector('.pin'); pin.style.left = '-1px'; pin.style.top = -(len * k) + 'px'; pin.style.height = (len * k) + 'px';
    const tx = el.querySelector('.tx'); tx.style.position = 'absolute'; tx.style.left = (-210 + clamp(P.x, 250, 830) - P.x) + 'px'; tx.style.width = '420px'; tx.style.textAlign = 'center'; tx.style.top = -(len + 92) + 'px'; tx.style.opacity = range(t, t0 + 0.15, t0 + 0.4); }
  // camera flash in Madrid
  $('flash').style.opacity = 0.5 * Math.max(0, 1 - Math.abs(t - FLASH - 0.03) / 0.14);
  // end card
  const en = $('end'); en.style.opacity = win(t, END[0], END[1] + 1, 0.5, 0.1); en.style.transform = `translateY(${(1 - easeOut(range(t, END[0], END[0] + 0.7))) * 22}px)`;
}

export function overlayEvents() {
  const ev = [];
  ev.push({ t: TITLE[0], kind: 'title' });
  HEADER.forEach((h, i) => { if (i > 0 && h[2] !== HEADER[i - 1][2]) ev.push({ t: h[0], kind: 'hdr' }); if (Array.isArray(h[3])) ev.push({ t: h[3][3], kind: 'roll', dur: h[3][4] - h[3][3], dir: 1 }); });
  DAYS.forEach((k, i) => { if (i > 0 && k[1] !== DAYS[i - 1][1]) { const t0 = DAYS[i - 1][0], t1 = k[0]; for (let s = 1; s <= 10; s++) ev.push({ t: t0 + (t1 - t0) * s / 11, kind: 'tick', soft: 1 }); ev.push({ t: t1, kind: 'tick' }); } });
  for (const c of CHIPS) ev.push({ t: c[0], kind: 'chip' });
  ev.push({ t: CARD[0], kind: 'card' }, ...MAPS.map(m => ({ t: m[2], kind: 'pin' })), { t: FLASH, kind: 'flash' }, { t: END[0], kind: 'end' });
  return ev.sort((a, b) => a.t - b.t);
}

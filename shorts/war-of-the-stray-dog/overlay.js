// On-screen graphics, after the reference POV style: small caps over a big line at the top, a day counter top-left,
// a serif title with one red word, italic captions with red keywords, fact chips, and labels pinned to the map.
// Pure function of t. overlayEvents() lists the moments that get a sound.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const win = (t, a, b, fi = 0.35, fo = 0.35) => ease(range(t, a, a + fi)) * (1 - ease(range(t, b - fo, b)));

// ---- schedules ----
export const TITLE = [0.25, 4.3];
// [t0, t1, small caps line, big line]   big line: a string, or ['year', from, to, a, b]
const HEADER = [
  [0.2, 5.0, 'Greece · Bulgaria border', 'Today'],
  [5.0, 7.05, 'Belasitsa mountains', ['year', 2026, 1925, 5.45, 6.35]],
  [7.05, 17.1, 'October 1925', 'Demir Kapia pass'],
  [17.1, 21.4, 'October 1925', 'The Balkans'],
  [21.4, 26.95, '22 October 1925', 'Into Bulgaria'],
  [26.95, 29.7, 'October 1925', 'Petrich'],
  [29.7, 33.3, 'October 1925', 'Sofia'],
  [33.3, 35.65, 'League of Nations Council', 'Paris'],
  [35.65, 37.3, '28 October 1925', 'Demir Kapia pass'],
  [37.3, 43.35, 'The archives', ['year', 1925, 2026, 37.45, 38.3]],
  [43.35, 56.0, 'Greece · Bulgaria border', 'Today'],
];
// days that Greek troops spent in Bulgaria: they crossed on 22 October and had all left by midnight on 28 October
const DAYS = [[21.4, 0], [27.0, 0], [27.6, 1], [33.35, 1], [34.0, 4], [35.7, 4], [36.4, 6]];
const CTR = [21.6, 37.3];
export const CARD = [-10, -9];
const CHIPS = [[8.1, 11.55, 'The story says the dog ran across, and he ran after it'], [13.3, 16.95, 'Greece reported a captain and a sentry killed'],
  [18.0, 21.25, 'Greece blamed Bulgaria and sent in its army'], [22.5, 26.8, 'They marched towards the town of Petrich'],
  [30.1, 33.2, 'Its soldiers were told not to fight back'], [33.6, 35.55, 'The order: stop fighting and pull back'], [35.95, 37.25, 'By midnight on 28 October, they were gone'],
  [39.3, 43.25, "Greece's version: an attack on a border post. No dog."], [44.0, 48.6, 'An inquiry blamed Greece, which paid Bulgaria £45,000'],
  [49.3, 53.1, "It's often called one of the League's great successes"]];
export const FLASHES = [15.3, 16.5];   // just before "shots" and just after "fired", so neither covers the narration
const END = [53.45, 56.0];
const MAPS = [['mapPet', 'petrich', 17.6, 21.4, 150], ['mapGR', 'greece', 18.5, 21.4, 0], ['mapBG', 'bulgaria', 18.8, 21.4, 0]]; // [element, scene anchor, t0, t1, pin length]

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
  { const ctr = $('ctr'); const op = win(t, CTR[0], CTR[1], 0.35, 0.4) * (1 - win(t, CARD[0] - 0.15, CARD[1] + 0.1, 0.3, 0.3)); ctr.style.opacity = op; const d = daysAt(t); $('ctrL').textContent = 'Greek troops in Bulgaria'; $('ctrN').innerHTML = `${d}<span class="u">${d === 1 ? 'day' : 'days'}</span>`;
    $('ctrR').style.transform = `scaleX(${easeOut(range(t, CTR[0], CTR[0] + 0.6))})`;
    $('ctrS').textContent = t < 36.4 ? 'since they crossed the border' : 'and then they went home'; }
  // captions: words appear as they are spoken
  const ci = CAPS.findIndex(c => t >= c.s && t < c.e);
  capEls.forEach((d, i) => { d.style.display = i === ci ? 'block' : 'none'; });
  if (ci >= 0) { const c = CAPS[ci]; const ws = capEls[ci].children; const fade = 1 - range(t, c.e - 0.12, c.e);
    c.words.forEach((w, j) => { const k = easeOut(range(t, w.s - 0.08, w.s + 0.1)); ws[j].style.opacity = k * fade; ws[j].style.transform = `translateY(${(1 - k) * 10}px)`; }); }
  $('cap').style.opacity = t > END[0] - 0.1 ? 0 : 1;
  $('cap').classList.toggle('dk', ci >= 0 && CAPS[ci].s >= 37.2 && CAPS[ci].s < 43.3);
  // fact chip
  const ch = CHIPS.find(c => t >= c[0] && t < c[1]); const chip = $('chip'); chip.classList.toggle('dk', !!ch && ch[0] >= 37.2 && ch[0] < 43.3);
  if (ch) { chip.innerHTML = `<b>—</b>${ch[2]}`; chip.style.opacity = win(t, ch[0], ch[1], 0.35, 0.35); chip.style.transform = `translateY(${(1 - easeOut(range(t, ch[0], ch[0] + 0.5))) * 14}px)`; } else chip.style.opacity = 0;
  // name card
  const cd = $('card'); cd.style.opacity = win(t, CARD[0], CARD[1], 0.4, 0.35); cd.style.transform = `translateY(${(1 - easeOut(range(t, CARD[0], CARD[0] + 0.6))) * 20}px)`;
  // map pins
  for (const [id, key, t0, t1, len] of MAPS) { const el = $(id), P = pins[key]; const op = P && P.z < 1 ? win(t, t0, t1, 0.3, 0.35) : 0; el.style.opacity = op; if (!op) continue;
    const k = easeOut(range(t, t0, t0 + 0.5)); el.style.left = P.x + 'px'; el.style.top = P.y + 'px'; const pin = el.querySelector('.pin'); if (pin) { pin.style.left = '-1px'; pin.style.top = -(len * k) + 'px'; pin.style.height = (len * k) + 'px'; }
    const tx = el.querySelector('.tx'); tx.style.position = 'absolute'; tx.style.left = (-210 + clamp(P.x, 250, 830) - P.x) + 'px'; tx.style.width = '420px'; tx.style.textAlign = 'center'; tx.style.top = (len ? -(len + 92) : -40) + 'px'; tx.style.opacity = range(t, t0 + 0.15, t0 + 0.4); }
  // muzzle flashes
  $('flash').style.opacity = FLASHES.reduce((m, f) => Math.max(m, 0.3 * Math.max(0, 1 - Math.abs(t - f - 0.02) / 0.09)), 0);
  // end card
  const en = $('end'); en.style.opacity = win(t, END[0], END[1] + 1, 0.5, 0.1); en.style.transform = `translateY(${(1 - easeOut(range(t, END[0], END[0] + 0.7))) * 22}px)`;
}

export function overlayEvents() {
  const ev = [];
  ev.push({ t: TITLE[0], kind: 'title' });
  HEADER.forEach((h, i) => { if (i > 0 && h[2] !== HEADER[i - 1][2]) ev.push({ t: h[0], kind: 'hdr' }); if (Array.isArray(h[3])) ev.push({ t: h[3][3], kind: 'roll', dur: h[3][4] - h[3][3], dir: 1 }); });
  DAYS.forEach((k, i) => { if (i > 0 && k[1] !== DAYS[i - 1][1]) { const t0 = DAYS[i - 1][0], t1 = k[0]; for (let s = 1; s <= 10; s++) ev.push({ t: t0 + (t1 - t0) * s / 11, kind: 'tick', soft: 1 }); ev.push({ t: t1, kind: 'tick' }); } });
  for (const c of CHIPS) ev.push({ t: c[0], kind: 'chip' });
  ev.push(...MAPS.map(m => ({ t: m[2], kind: 'pin' })), { t: END[0], kind: 'end' });
  return ev.sort((a, b) => a.t - b.t);
}

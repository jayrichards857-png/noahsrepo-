// Documentary overlays in serif type: a place/date header with a rolling clock, a counter (top left), cream-paper
// captions revealed word by word, an archival info card, the title and the end card. Everything is a pure function of t.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const easeOut = k => 1 - Math.pow(1 - k, 3);
const easeInOut = k => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);

// ---------- schedules ----------
// clock: minutes after midnight (MYT and Beijing time are both UTC+8)
const clockMin = t => {
  if (t < 6.2) return 40;
  if (t < 16.0) return 40 + easeInOut(range(t, 6.2, 6.55));
  return 41 + 40 * easeInOut(range(t, 16.0, 18.3));
};
export const HEADER = [
  [0.85, 'Saturday · 8 March 2014', clockMin],
  [31.0, 'Kuala Lumpur', 'March 2014'],
  [34.25, 'Beijing · 8 March 2014', () => 6 * 60 + 30],
  [37.1, 'South China Sea', 'March 2014'],
  [39.75, 'Indian Ocean · 8 March 2014', () => 8 * 60 + 19],
  [42.9, 'Southern Indian Ocean', '24 March 2014'],
  [46.65, 'Southern Indian Ocean', '2014 – 2017'],
  [50.7, 'Saint-André, Réunion', '29 July 2015'],
  [56.6, 'Southern Indian Ocean', '2018 – 2026'],
  [59.35, 'Kuala Lumpur', 'December 2026'],
  [67.45, null],
];
export const PINGS = [40.05, 40.4, 40.75, 41.1, 41.45, 41.95, 42.35];
export const COUNTER = [
  [8.7, 'On board', '227 passengers · 12 crew', t => 239 * easeOut(range(t, 9.35, 10.65)), 3, ''],
  [15.25, 'Minutes after takeoff', 'then the transponder went silent', t => 40 * easeInOut(range(t, 16.0, 18.3)), 2, ''],
  [28.5, null],
  [39.9, 'Satellite pings', 'the only trace after radar was lost', t => PINGS.filter(p => t >= p).length, 1, ''],
  [42.9, null],
  [46.7, 'Seafloor searched', 'square kilometres, 2014 – 2017', t => 120000 * easeInOut(range(t, 46.9, 50.3)), 6, 'km²'],
  [50.75, 'Days missing', 'when the first piece washed ashore', () => 508, 4, ''],
  [53.85, null],
  [59.45, 'Days missing', 'and counting', t => 508 + (4661 - 508) * easeInOut(range(t, 60.0, 62.7)), 4, ''],
  [67.45, null],
];
export const TITLE = [0.12, 4.85];
export const INFO = [
  [5.3, 8.35, 'left', 'Flight record', 'Flight MH370', 'Boeing 777-200ER · 9M-MRO', 'Kuala Lumpur → Beijing · 00:41'],
  [54.0, 56.5, 'right', 'Evidence', 'Right flaperon', 'Found 29 July 2015, Réunion', 'Confirmed from 9M-MRO'],
];
export const END = [67.55, 70.4];

// ---------- rolling digits ----------
function wheelSet(el, n, { sep = null } = {}) {
  el.innerHTML = ''; const wheels = [];
  for (let i = n - 1; i >= 0; i--) {
    const w = document.createElement('span'); w.className = 'roll'; const s = document.createElement('span'); s.className = 'strip';
    for (let d = 0; d <= 10; d++) { const c = document.createElement('div'); c.textContent = d % 10; s.appendChild(c); }
    w.appendChild(s); el.appendChild(w); wheels[i] = { w, s };
    if (sep && sep(i)) { const c = document.createElement('span'); c.className = sep(i) === ':' ? 'colon' : 'sep'; c.textContent = sep(i); el.appendChild(c); }
  }
  return wheels;
}
const snap = v => { const i = Math.floor(v), f = v - i; return i + easeOut(clamp((f - 0.6) / 0.4)); }; // digits hold, then roll quickly into the next
function setWheels(wheels, v, h, hideLead = true) {
  v = snap(Math.max(0, v)); let lead = true;
  for (let k = wheels.length - 1; k >= 0; k--) {
    const p = Math.pow(10, k); let pos;
    if (k === 0) pos = v % 10; else { const below = v % p; pos = Math.floor(v / p) % 10 + clamp(below - (p - 1)); }
    wheels[k].s.style.transform = `translateY(${-pos * h}px)`;
    if (Math.floor(v / p) % 10 !== 0 || k === 0) lead = false;
    wheels[k].w.style.display = hideLead && lead ? 'none' : '';
  }
}
// clock wheels: HH:MM where minutes roll 0-59
function clockSet(el) {
  el.innerHTML = '';
  const mk = digits => { const w = document.createElement('span'); w.className = 'roll'; const s = document.createElement('span'); s.className = 'strip'; for (const d of digits) { const c = document.createElement('div'); c.textContent = d; s.appendChild(c); } w.appendChild(s); el.appendChild(w); return s; };
  const D10 = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0];
  const H1 = mk(D10), H0 = mk(D10); const c = document.createElement('span'); c.className = 'colon'; c.textContent = ':'; el.appendChild(c); const M1 = mk([0, 1, 2, 3, 4, 5, 0]), M0 = mk(D10);
  return m => { // m: minutes after midnight (fractional); each wheel rolls into its next digit as the one below it wraps
    m = snap(m); const mm = m % 60, hh = Math.floor(m / 60) + clamp(mm - 59);
    const m0 = mm % 10, m1 = Math.floor(mm / 10) + clamp(mm % 10 - 9);
    const h0 = hh % 10, h1 = Math.floor(hh / 10) + clamp(hh % 10 - 9);
    const set = (s, v) => { s.style.transform = `translateY(${-v * 84}px)`; };
    set(M0, m0); set(M1, m1); set(H0, h0); set(H1, h1);
  };
}

// ---------- captions ----------
let CAPS = [], capIdx = -2, capWords = [];
export function setCaptions(c) { CAPS = c; }
function buildCard(c) {
  const card = $('capcard'); card.innerHTML = ''; capWords = [];
  c.words.forEach(w => { const el = document.createElement('span'); el.className = 'w' + (w.k ? ' k' : ''); el.textContent = w.w; card.appendChild(el); card.appendChild(document.createTextNode(' ')); capWords.push({ ...w, el }); });
}
function updateCaptions(t) {
  const i = CAPS.findIndex(c => t >= c.s && t < c.e), card = $('capcard');
  if (i !== capIdx) { capIdx = i; if (i >= 0) buildCard(CAPS[i]); }
  if (i < 0) { card.style.opacity = 0; return; }
  const c = CAPS[i], k = easeOut(range(t, c.s, c.s + 0.18)), out = range(t, c.e - 0.12, c.e);
  card.style.opacity = k * (1 - out); card.style.transform = `translateY(${(1 - k) * 18}px)`;
  for (const w of capWords) {
    const a = easeOut(range(t, w.s - 0.06, w.s + 0.16));
    w.el.style.opacity = 0.0 + a; w.el.style.filter = a < 1 ? `blur(${(1 - a) * 5}px)` : 'none'; w.el.style.transform = `translateY(${(1 - a) * 10}px)`;
    if (w.k) w.el.style.setProperty('--u', easeOut(range(t, w.s + 0.05, w.s + 0.45)));
  }
}

// ---------- init ----------
let clock = null, cw = null, cDigits = -1, hdrKey = null;
export function initOverlay() {
  // film grain tiles (deterministic)
  const gc = $('grain'), gg = gc.getContext('2d');
  const tiles = Array.from({ length: 6 }, (_, k) => { const im = gg.createImageData(540, 960); let s = 99 + k * 7919; for (let i = 0; i < im.data.length; i += 4) { s = (s * 16807) % 2147483647; const v = (s / 2147483647) * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } return im; });
  initOverlay.grain = f => gg.putImageData(tiles[f % tiles.length], 0, 0);
}

// ---------- per-frame update ----------
export function updateOverlay(t) {
  initOverlay.grain && initOverlay.grain(Math.round(t * 30));
  // header
  let hi = -1; HEADER.forEach((e, j) => { if (t >= e[0]) hi = j; });
  const hdr = $('hdr');
  if (hi < 0) hdr.style.opacity = 0;
  else {
    const e = HEADER[hi], prev = HEADER[hi - 1];
    const dip = prev && prev[1] ? (t < e[0] + 0.3 ? Math.min(1, Math.abs(t - e[0]) / 0.3) : 1) : 1;
    if (!e[1]) hdr.style.opacity = 1 - range(t, e[0], e[0] + 0.35);
    else {
      const first = !prev || !prev[1];
      hdr.style.opacity = first ? easeOut(range(t, e[0], e[0] + 0.5)) : easeOut(range(t, e[0], e[0] + 0.35));
      hdr.style.transform = `translateY(${first ? (1 - easeOut(range(t, e[0], e[0] + 0.5))) * -12 : 0}px)`;
      const key = hi;
      if (hdrKey !== key) {
        hdrKey = key; $('h1').textContent = e[1];
        if (typeof e[2] === 'function') { clock = clockSet($('h2')); } else { clock = null; $('h2').innerHTML = `<span class="txt">${e[2]}</span>`; }
      }
      if (clock) clock(e[2](t));
    }
  }
  // counter
  let ci = -1; COUNTER.forEach((e, j) => { if (t >= e[0]) ci = j; });
  const ctr = $('ctr');
  if (ci < 0) ctr.style.opacity = 0;
  else if (!COUNTER[ci][1]) ctr.style.opacity = 1 - range(t, COUNTER[ci][0], COUNTER[ci][0] + 0.35);
  else {
    const e = COUNTER[ci], prev = COUNTER[ci - 1], first = !prev || !prev[1];
    const k = easeOut(range(t, e[0], e[0] + 0.4));
    ctr.style.opacity = k; ctr.style.transform = `translateX(${(1 - k) * -16}px)`;
    if (cDigits !== ci) { cDigits = ci; $('clab').textContent = e[1]; $('csub').textContent = e[2]; cw = wheelSet($('cnum'), e[4], { sep: i => (i === 3 && e[4] > 4 ? ',' : null) }); if (e[5]) { const u = document.createElement('span'); u.id = 'cunit'; u.textContent = e[5]; $('cnum').appendChild(u); } }
    setWheels(cw, e[3](t), 104);
    $('crule').style.transform = `scaleX(${easeOut(range(t, e[0] + 0.1, e[0] + 0.7))})`;
  }
  // title
  const title = $('title'), [ta, tb] = TITLE;
  if (t < ta || t > tb) title.style.opacity = 0;
  else {
    title.style.opacity = Math.min(easeOut(range(t, ta, ta + 0.6)), 1 - range(t, tb - 0.4, tb));
    const rk = easeOut(range(t, ta + 0.1, ta + 0.9));
    title.querySelectorAll('.rule i').forEach(i => i.style.transform = `scaleX(${rk})`);
    $('tA').style.opacity = easeOut(range(t, ta + 0.2, ta + 0.8));
    $('tB').style.opacity = easeOut(range(t, ta + 0.5, ta + 1.1)); $('tB').style.letterSpacing = `${0.01 + 0.06 * (1 - easeOut(range(t, ta + 0.5, ta + 1.6)))}em`;
    $('tC').style.opacity = easeOut(range(t, ta + 1.0, ta + 1.6));
    title.style.transform = `translateY(${range(t, tb - 0.4, tb) * -20}px)`;
  }
  // info card
  const inf = INFO.find(([a, b]) => t >= a && t < b), info = $('info');
  if (!inf) info.style.opacity = 0;
  else {
    const [a, b, side, l1, l2, l3, l4] = inf;
    if (info.dataset.k !== l2) { info.dataset.k = l2; $('i1').textContent = l1; $('i2').textContent = l2; $('i3').textContent = l3; $('i4').textContent = l4; info.style.left = side === 'left' ? '58px' : ''; info.style.right = side === 'right' ? '58px' : ''; }
    const k = easeOut(range(t, a, a + 0.35)), o = range(t, b - 0.3, b);
    info.style.opacity = k * (1 - o); info.style.transform = `translateY(${(1 - k) * 22}px) rotate(${side === 'left' ? -1.2 : 1.2}deg)`;
  }
  updateCaptions(t);
  // end card
  const [ea, eb] = END, ek = easeOut(range(t, ea, ea + 0.6));
  $('endbg').style.opacity = ek * 0.85;
  const end = $('end'); end.style.opacity = ek;
  end.querySelectorAll('.rule i').forEach(i => i.style.transform = `scaleX(${easeOut(range(t, ea + 0.2, ea + 1.0))})`);
  $('eB').style.opacity = easeOut(range(t, ea + 0.1, ea + 0.7)); $('eC').style.opacity = easeOut(range(t, ea + 0.6, ea + 1.2)); $('eD').style.opacity = easeOut(range(t, ea + 1.1, ea + 1.8));
  $('black').style.opacity = range(t, eb - 0.45, eb - 0.05);
}

// sound cues for the mix: clock / counter ticks, card swishes, title
export function overlayEvents() {
  const ev = [];
  ev.push(['tick', 6.38]);
  for (let m = 42; m <= 81; m++) { // the clock rolls through 40 minutes
    let lo = 16.0, hi = 18.3; for (let i = 0; i < 30; i++) { const mid = (lo + hi) / 2; if (41 + 40 * easeInOut(range(mid, 16.0, 18.3)) < m) lo = mid; else hi = mid; } ev.push(['tick', hi]);
  }
  for (const n of [50, 100, 150, 200, 239]) { let lo = 9.35, hi = 10.65; for (let i = 0; i < 30; i++) { const mid = (lo + hi) / 2; if (239 * easeOut(range(mid, 9.35, 10.65)) < n) lo = mid; else hi = mid; } ev.push(['tickSoft', hi]); }
  for (const p of PINGS) ev.push(['tickSoft', p]);
  for (let k = 1; k <= 24; k++) ev.push(['tickSoft', 46.9 + (50.3 - 46.9) * k / 25]);
  for (let k = 1; k <= 18; k++) ev.push(['tickSoft', 60.0 + 2.7 * k / 19]);
  for (const c of CAPS) ev.push(['card', c.s]);
  for (const [a] of INFO) ev.push(['paper', a]);
  for (const [t0, l] of HEADER) if (l && t0 > 1) ev.push(['hdr', t0]);
  ev.push(['title', TITLE[0] + 0.5]); ev.push(['end', END[0] + 0.1]);
  return ev;
}

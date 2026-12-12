// Airport-themed documentary overlays. Same layout family as the other docs (place/date header, counter top left,
// cream-paper captions, archival card, end card) but dressed as an airport: split-flap departure-board tiles,
// a boarding-pass info card with a rubber stamp, and ticket-shaped captions. Everything is a pure function of t.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const easeOut = k => 1 - Math.pow(1 - k, 3);

// ---------- schedules ----------
const PLACE = 'Ciudad Real · Spain';
export const HEADER = [ // [time, small line, flap text]
  [0.2, "The story of Spain's", 'GHOST AIRPORT'],
  [8.5, PLACE, 'DEC 2008'],
  [23.6, PLACE, '2009–2011'],
  [30.15, PLACE, 'APR 2012'],
  [34.9, PLACE, 'JUL 2015'],
  [40.55, null],
];
export const COUNTER = [ // [time, rows [label, flap text, flaps start], sub line]
  [1.1, [['Construction cost', '$480M', 1.32]], 'estimates run as high as €1 billion'],
  [3.85, [['Built for', 'MILLIONS', 4.02]], 'of passengers a year'],
  [6.1, null],
  [14.4, [['Runway', '4,000 M', 14.62]], 'one of the longest in Europe'],
  [19.15, null],
  [24.75, [['Passengers', '100,000', 25.7]], 'in total, over its first few years'],
  [28.3, null],
  [40.95, [['Construction cost', '$480M', 41.2], ['Only bid', '€10,000', 43.3]], 'the 2015 bid was later rejected as too low'],
  [45.15, null],
];
export const PASS = [
  { a: 9.55, b: 13.95, side: 'right', band: 'Boarding pass · Opening day', title: 'Ciudad Real Central Airport',
    fields: [['Opened', 'Dec 2008'], ['Region', 'La Mancha'], ['Funding', 'Private']], note: "Spain's first privately financed airport", code: 'CQM', stamp: ['Opened', 11.14] },
  { a: 35.25, b: 40.5, side: 'left', band: 'Court auction · Lot 1', title: 'Ciudad Real Airport',
    fields: [['Date', '17 Jul 2015'], ['Bids', 'Only one'], ['Offer', '€10,000']], note: 'Rejected as too low · sold in 2016 for €56.2M', code: 'LOT', stamp: ['Only bid', 39.74] },
];
export const DREAM = [3.0, 6.2];
export const END = [45.2, 47.0];

// ---------- split-flap tiles ----------
const ALPH = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789$€,.–-·';
export const FLIP = 0.052, STAGGER = 0.045;
const hash = (a, b) => { let h = (a * 374761393 + b * 668265263) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
// a row's plan: for each character, the chars it flips through (from what was there before) and when it starts
function plan(text, start, key, prev = '') {
  return [...text].map((ch, i) => {
    if (ch === ' ') return null;
    const ti = ALPH.indexOf(ch), n = 5 + Math.floor(hash(i + 3, key) * 7), seq = [];
    for (let k = n; k >= 1; k--) seq.push(ALPH[((ti - k) % ALPH.length + ALPH.length) % ALPH.length]);
    seq.push(ch); seq[0] = prev[i] && prev[i] !== ' ' ? prev[i] : ' ';
    return { ch, seq, st: start + i * STAGGER };
  });
}
function build(el, P) {
  el.innerHTML = '';
  return P.map(p => {
    if (!p) { const g = document.createElement('span'); g.className = 'fgap'; el.appendChild(g); return null; }
    const d = document.createElement('span'); d.className = 'tile' + (',.·'.includes(p.ch) ? ' narrow' : '');
    d.innerHTML = '<span class="h top"><b></b></span><span class="h bot"><b></b></span><span class="h ft"><b></b></span><span class="h fb"><b></b></span><i class="hinge"></i>';
    el.appendChild(d); const [top, bot, ft, fb] = d.querySelectorAll('.h');
    return { top: top.firstChild, bot: bot.firstChild, ft, fb, ftb: ft.firstChild, fbb: fb.firstChild };
  });
}
const txt = (el, s) => { if (el.textContent !== s) el.textContent = s; };
function flapSet(T, P, t) {
  T.forEach((x, i) => {
    if (!x) return;
    const { seq, st } = P[i], n = seq.length - 1; let a, b, p;
    if (t < st) { a = b = seq[0]; p = 1; }
    else { const m = Math.floor((t - st) / FLIP); if (m >= n) { a = b = seq[n]; p = 1; } else { a = seq[m]; b = seq[m + 1]; p = (t - st) / FLIP - m; } }
    txt(x.top, b); txt(x.bot, p >= 1 ? b : a); txt(x.ftb, a); txt(x.fbb, b);
    if (p >= 1) { x.ft.style.display = 'none'; x.fb.style.display = 'none'; }
    else if (p < 0.5) { x.ft.style.display = ''; x.fb.style.display = 'none'; x.ft.style.transform = `rotateX(${-p * 180}deg)`; x.ft.style.filter = `brightness(${1 - p * 0.8})`; }
    else { x.ft.style.display = 'none'; x.fb.style.display = ''; x.fb.style.transform = `rotateX(${(1 - p) * 180}deg)`; x.fb.style.filter = `brightness(${0.6 + (p - 0.5) * 0.8})`; }
  });
}
const flipTimes = P => P.flatMap(p => (p ? p.seq.slice(1).map((_, k) => p.st + k * FLIP) : []));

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
  card.style.opacity = k * (1 - out); card.style.transform = `translateY(${(1 - k) * 18}px) rotate(${(1 - k) * -1.5}deg)`;
  for (const w of capWords) {
    const a = easeOut(range(t, w.s - 0.06, w.s + 0.16));
    w.el.style.opacity = a; w.el.style.filter = a < 1 ? `blur(${(1 - a) * 5}px)` : 'none'; w.el.style.transform = `translateY(${(1 - a) * 10}px)`;
    if (w.k) w.el.style.setProperty('--u', easeOut(range(t, w.s + 0.05, w.s + 0.45)));
  }
}

// ---------- init ----------
const PLANE = '<svg class="pl" viewBox="0 0 24 24"><path d="M12 2C13 2 13.6 3 13.6 4.5V9.5L21 14V16L13.6 13.8V18.5L16 20.3V22L12 21L8 22V20.3L10.4 18.5V13.8L3 16V14L10.4 9.5V4.5C10.4 3 11 2 12 2Z"/></svg>';
const H = { key: null, P: null, T: null }, C = { key: null, rows: [] }, E = { P: null, T: null };
let passKey = null, endPlan = null;
const endText = 'CLOSED';
export function initOverlay() {
  const gc = $('grain'), gg = gc.getContext('2d');
  const tiles = Array.from({ length: 6 }, (_, k) => { const im = gg.createImageData(540, 960); let s = 99 + k * 7919; for (let i = 0; i < im.data.length; i += 4) { s = (s * 16807) % 2147483647; const v = (s / 2147483647) * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } return im; });
  initOverlay.grain = f => gg.putImageData(tiles[f % tiles.length], 0, 0);
  document.querySelectorAll('.plane').forEach(e => { e.innerHTML = PLANE; });
  endPlan = plan(endText, END[0] + 0.45, 99);
  E.T = build($('eB'), endPlan);
}
function headerPlan(i) { // flap plans chain from the previous header's text
  const e = HEADER[i], prev = i > 0 && HEADER[i - 1][2] ? HEADER[i - 1][2] : '';
  return plan(e[2], e[0] + (prev ? 0.05 : 0.25), 10 + i, prev);
}
function counterPlan(i) { return COUNTER[i][1].map(([, text, st], r) => plan(text, st, 40 + i * 3 + r)); }
function barcode(seed) {
  const R = k => hash(seed, k); let y = 0, s = [];
  for (let k = 0; y < 100; k++) { const w = 0.6 + R(k) * 2.4, gap = 0.5 + R(k + 50) * 1.6; s.push(`#2a211a ${y}%`, `#2a211a ${Math.min(100, y + w)}%`, `transparent ${Math.min(100, y + w)}%`, `transparent ${Math.min(100, y + w + gap)}%`); y += w + gap; }
  return `linear-gradient(180deg, ${s.join(',')})`;
}

// ---------- per-frame update ----------
export function updateOverlay(t) {
  initOverlay.grain && initOverlay.grain(Math.round(t * 30));
  // dream glow over the "expected" crowd
  $('dream').style.opacity = Math.min(range(t, DREAM[0], DREAM[0] + 0.35), 1 - range(t, DREAM[1] - 0.15, DREAM[1])) * 0.9;
  // header
  let hi = -1; HEADER.forEach((e, j) => { if (t >= e[0]) hi = j; });
  const hdr = $('hdr');
  if (hi < 0) hdr.style.opacity = 0;
  else if (!HEADER[hi][1]) hdr.style.opacity = 1 - range(t, HEADER[hi][0], HEADER[hi][0] + 0.35);
  else {
    const e = HEADER[hi], prev = HEADER[hi - 1], first = !prev || !prev[1];
    if (H.key !== hi) {
      const oldH1 = $('h1t').textContent;
      H.key = hi; H.P = headerPlan(hi); H.T = build($('h2'), H.P); $('h1t').textContent = e[1];
      H.h1New = oldH1 !== e[1] && !first;
    }
    const k = easeOut(range(t, e[0], e[0] + 0.5));
    hdr.style.opacity = first ? k : 1; hdr.style.transform = `translateY(${first ? (1 - k) * -12 : 0}px)`;
    $('h1').style.opacity = H.h1New ? easeOut(range(t, e[0], e[0] + 0.4)) : 1;
    flapSet(H.T, H.P, t);
  }
  // counter
  let ci = -1; COUNTER.forEach((e, j) => { if (t >= e[0]) ci = j; });
  const ctr = $('ctr');
  if (ci < 0) ctr.style.opacity = 0;
  else if (!COUNTER[ci][1]) ctr.style.opacity = 1 - range(t, COUNTER[ci][0], COUNTER[ci][0] + 0.35);
  else {
    const e = COUNTER[ci], k = easeOut(range(t, e[0], e[0] + 0.4));
    ctr.style.opacity = k; ctr.style.transform = `translateX(${(1 - k) * -16}px)`;
    if (C.key !== ci) {
      C.key = ci; const P = counterPlan(ci), box = $('crows'); box.innerHTML = '';
      C.rows = e[1].map(([label], r) => {
        const row = document.createElement('div'); row.className = 'crow';
        row.innerHTML = `<div class="clab">${label}</div><div class="flaps cnum${r ? ' red' : ''}"></div>`; box.appendChild(row);
        return { row, P: P[r], T: build(row.querySelector('.cnum'), P[r]), st: e[1][r][2] };
      });
      $('csub').textContent = e[2];
    }
    C.rows.forEach((R, r) => { const a = r ? easeOut(range(t, R.st - 0.35, R.st)) : 1; R.row.style.opacity = a; R.row.style.transform = `translateY(${(1 - a) * 10}px)`; flapSet(R.T, R.P, t); });
    $('crule').style.transform = `scaleX(${easeOut(range(t, e[0] + 0.1, e[0] + 0.7))})`;
    $('csub').style.opacity = easeOut(range(t, e[0] + 0.3, e[0] + 0.8));
  }
  // boarding pass
  const ps = PASS.find(p => t >= p.a && t < p.b), pass = $('pass');
  if (!ps) pass.style.opacity = 0;
  else {
    if (passKey !== ps.a) {
      passKey = ps.a; $('pA').textContent = ps.band; $('pT').textContent = ps.title; $('pN').textContent = ps.note; $('pC').textContent = ps.code; $('sT').textContent = ps.stamp[0];
      $('pF').innerHTML = ps.fields.map(([l, v]) => `<div class="fld"><div class="fl">${l}</div><div class="fv">${v}</div></div>`).join('');
      $('bar').style.backgroundImage = barcode(Math.round(ps.a * 10));
      pass.style.left = ps.side === 'left' ? '50px' : ''; pass.style.right = ps.side === 'right' ? '50px' : '';
    }
    const k = easeOut(range(t, ps.a, ps.a + 0.4)), o = range(t, ps.b - 0.3, ps.b), tilt = ps.side === 'left' ? -1.6 : 1.6;
    pass.style.opacity = k * (1 - o); pass.style.transform = `translateY(${(1 - k) * 26}px) rotate(${tilt * (0.6 + 0.4 * (1 - k))}deg)`;
    $('pF').querySelectorAll('.fld').forEach((f, j) => { const a = easeOut(range(t, ps.a + 0.25 + j * 0.12, ps.a + 0.55 + j * 0.12)); f.style.opacity = a; f.style.transform = `translateY(${(1 - a) * 8}px)`; });
    const ts = ps.stamp[1], sk = range(t, ts, ts + 0.11), st = $('stamp');
    st.style.opacity = t < ts ? 0 : 0.88 * Math.min(1, sk * 1.6);
    const shake = t >= ts && t < ts + 0.25 ? Math.sin((t - ts) * 90) * (1 - (t - ts) / 0.25) * 2.5 : 0;
    st.style.transform = `rotate(-13deg) scale(${1 + (1 - easeOut(sk)) * 1.3})`;
    $('pmain').style.transform = `translate(${shake}px, ${Math.abs(shake) * 0.6}px)`;
  }
  updateCaptions(t);
  // end card
  const [ea, eb] = END, ek = easeOut(range(t, ea, ea + 0.6));
  $('endbg').style.opacity = ek * 0.88;
  const end = $('end'); end.style.opacity = ek;
  end.querySelectorAll('.rule i').forEach(i => i.style.transform = `scaleX(${easeOut(range(t, ea + 0.2, ea + 1.0))})`);
  $('eA').style.opacity = easeOut(range(t, ea + 0.15, ea + 0.6));
  flapSet(E.T, endPlan, t);
  $('eC').style.opacity = easeOut(range(t, ea + 0.75, ea + 1.3)); $('eD').style.opacity = easeOut(range(t, ea + 1.0, ea + 1.6)) * 0.85;
  $('black').style.opacity = range(t, eb - 0.4, eb - 0.04);
}

// sound cues for the mix
export function overlayEvents() {
  const ev = [];
  HEADER.forEach((e, i) => { if (e[2]) flipTimes(headerPlan(i)).forEach(x => ev.push(['flap', x])); });
  COUNTER.forEach((e, i) => { if (e[1]) counterPlan(i).forEach(P => flipTimes(P).forEach(x => ev.push(['flap', x]))); });
  flipTimes(plan(endText, END[0] + 0.45, 99)).forEach(x => ev.push(['flap', x]));
  for (const c of CAPS) ev.push(['card', c.s]);
  for (const p of PASS) { ev.push(['paper', p.a]); ev.push(['stamp', p.stamp[1]]); }
  for (const e of COUNTER) if (e[1]) ev.push(['hdr', e[0]]);
  ev.push(['end', END[0] + 0.1]);
  return ev.sort((a, b) => a[1] - b[1]);
}

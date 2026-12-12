// Castle-themed documentary overlays. Same layout family as the other Shorts (place/date header, counter top left,
// info card, cream captions, end card) but built from the story's own materials: every big letter and number is a
// carved stone block that drops into place, info cards are parchment with a wax seal (or a council notice, or a
// newspaper clipping), and captions sit on a parchment scroll. Everything is a pure function of t.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const easeOut = k => 1 - Math.pow(1 - k, 3);
const easeInOut = k => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);

// ---------- schedules ----------
const PLACE = 'Mynyddislwyn · South Wales';
export const HEADER = [ // [time, small line, stone text]
  [0.25, 'The man who built', 'HIS OWN CASTLE'],
  [4.0, PLACE, '2019'],
  [18.15, PLACE, '2020'],
  [18.85, PLACE, '2021'],
  [19.55, PLACE, '2022'],
  [20.3, null],
  [23.0, PLACE, '2023'],
  [31.5, null],
  [35.3, 'Caerphilly County Borough', '2024'],
  [40.4, null],
];
export const COUNTER = [ // [time, label, [[time, text]...], unit, sub line]
  [13.35, 'Stone carried by hand', [[13.5, '0'], [13.85, '5'], [14.2, '10'], [14.55, '20'], [14.9, '35'], [15.25, '50'], [15.6, '65'], [15.95, '80'], [16.35, '100+']], 'tonnes', 'gathered locally · laid dry, no cement'],
  [17.45, null],
  [41.9, 'People helped there', [[42.1, '10,000+']], '', 'veterans, families and NHS staff, through his charity'],
  [44.95, null],
];
export const CARDS = [
  { a: 4.25, b: 6.4, side: 'right', kind: 'parch', band: 'The builder', title: 'Mikey Allen', fields: [['Served', 'Royal Welsh'], ['Tour', 'Afghanistan']], note: 'An army veteran who wanted a place where veterans could heal', seal: 4.95 },
  { a: 35.6, b: 40.3, side: 'right', kind: 'notice', band: 'Caerphilly Council', title: 'Planning enforcement', fields: [['Year', '2024'], ['Permission', 'None'], ['Land', 'Farmland']], note: 'Order: the castle must be taken down', stamp: ['Breach', 38.5] },
  { a: 40.7, b: 44.95, side: 'right', kind: 'clip', band: 'BBC News · 2024', title: '“Castle on hill visited by thousands must come down”', fields: [], note: 'Mikey Allen appealed the decision' },
];
export const DREAM = [[6.85, 8.0, 0.5], [29.8, 31.2, 0.3]];
export const WIPE = [20.85, 22.55];
export const END = [49.4, 52.0];

// ---------- stone tiles ----------
const STONES = [['#a3a69d', '#80847c'], ['#9e9b8f', '#7d7a6e'], ['#92988f', '#727872'], ['#a69e8e', '#857c6c'], ['#9a9d94', '#787c73'], ['#a09a90', '#7f786d']];
const DROP = 0.16, STAG = 0.055, FALL = 0.22;
const hash = (a, b) => { let h = (a * 374761393 + b * 668265263) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
// plan a row: which characters change, and when each new block lands (old blocks fall away)
function rowPlan(text, prev, ts, key) {
  let n = 0;
  return [...text].map((ch, i) => {
    const old = prev ? prev[i] : undefined, changed = old !== ch;
    const st = changed && ch !== ' ' ? ts + n++ * STAG : -1;
    return { ch, old: changed && old && old !== ' ' ? old : null, st, key: key * 31 + i };
  });
}
function buildRow(el, P) {
  el.innerHTML = '';
  return P.map(p => {
    const s = document.createElement('span'); s.className = 'st' + (p.ch === ' ' ? ' gap' : ',.·'.includes(p.ch) ? ' narrow' : ''); el.appendChild(s);
    if (p.ch === ' ') return null;
    const mk = (ch, seed) => { const b = document.createElement('b'); b.textContent = ch; const c = STONES[Math.floor(hash(seed, 7) * STONES.length)], r = k => 6 + Math.round(hash(seed, k) * 7);
      b.style.setProperty('--c1', c[0]); b.style.setProperty('--c2', c[1]); b.style.setProperty('--br', `${r(1)}px ${r(2)}px ${r(3)}px ${r(4)}px`); b.dataset.rot = ((hash(seed, 9) - 0.5) * 4).toFixed(2); s.appendChild(b); return b; };
    const nb = mk(p.ch, p.key * 13 + p.ch.charCodeAt(0)), ob = p.old ? mk(p.old, p.key * 13 + p.old.charCodeAt(0)) : null; if (ob) ob.className = 'old';
    return { nb, ob };
  });
}
function rowSet(T, P, t) {
  T.forEach((x, i) => {
    if (!x) return; const p = P[i], rot = +x.nb.dataset.rot;
    if (p.st < 0) { x.nb.style.opacity = 1; x.nb.style.transform = `rotate(${rot}deg)`; }
    else {
      const k = (t - p.st) / DROP;
      let y = 0, sy = 1;
      if (k < 1) y = -48 * (1 - k * k); else { const b = (t - p.st - DROP) / 0.14; if (b < 1) { y = -6 * Math.sin(Math.PI * b); sy = 1 - 0.07 * Math.sin(Math.PI * Math.min(1, b * 2)); } }
      x.nb.style.opacity = clamp(k * 3); x.nb.style.transform = `translateY(${y}px) rotate(${rot}deg) scaleY(${sy})`;
    }
    if (x.ob) { const k = clamp((t - p.st + 0.05) / FALL); x.ob.style.display = k >= 1 ? 'none' : ''; x.ob.style.opacity = 1 - k * k; x.ob.style.transform = `translateY(${70 * k * k}px) rotate(${+x.ob.dataset.rot + 14 * k}deg)`; }
  });
}
const landTimes = P => P.filter(p => p.st >= 0).map(p => p.st + DROP);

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
  const c = CAPS[i], k = easeOut(range(t, c.s, c.s + 0.2)), out = range(t, c.e - 0.12, c.e);
  card.style.opacity = k * (1 - out); card.style.transform = `scaleX(${0.9 + 0.1 * k}) translateY(${(1 - k) * 14}px)`;
  for (const w of capWords) {
    const a = easeOut(range(t, w.s - 0.06, w.s + 0.16));
    w.el.style.opacity = a; w.el.style.filter = a < 1 ? `blur(${(1 - a) * 5}px)` : 'none'; w.el.style.transform = `translateY(${(1 - a) * 10}px)`;
    if (w.k) w.el.style.setProperty('--u', easeOut(range(t, w.s + 0.05, w.s + 0.45)));
  }
}

// ---------- init ----------
const TOWER = '<svg class="ic" viewBox="0 0 24 24"><path d="M5 2h3v2h2.5V2h3v2H16V2h3v6l-2 2v10h2v2H5v-2h2V10L5 8V2Zm7 11a2 2 0 0 0-2 2v5h4v-5a2 2 0 0 0-2-2Z"/></svg>';
const H = { key: null }, C = { key: null, step: null }, E = {};
let cardKey = null;
const endText = 'ONE MAN';
export function initOverlay() {
  const gc = $('grain'), gg = gc.getContext('2d');
  const tiles = Array.from({ length: 6 }, (_, k) => { const im = gg.createImageData(540, 960); let s = 99 + k * 7919; for (let i = 0; i < im.data.length; i += 4) { s = (s * 16807) % 2147483647; const v = (s / 2147483647) * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } return im; });
  initOverlay.grain = f => gg.putImageData(tiles[f % tiles.length], 0, 0);
  document.querySelectorAll('.tw').forEach(e => { e.innerHTML = TOWER; });
  E.P = rowPlan(endText, null, END[0] + 0.45, 99); E.T = buildRow($('eB'), E.P);
  $('wtA').style.left = ''; $('wtA').style.right = '60px'; $('wtA').style.textAlign = 'right'; $('wtB').style.right = ''; $('wtB').style.left = '60px'; $('wtB').style.textAlign = 'left';
}
// header plans: a new line of a different length replaces the old one (old blocks fall); same length only swaps changed blocks
function headerPlans(i) {
  const e = HEADER[i], p = i > 0 ? HEADER[i - 1] : null, prev = p && p[2] ? p[2] : null, same = prev && prev.length === e[2].length;
  return { P: rowPlan(e[2], same ? prev : null, e[0] + (prev && !same ? 0.12 : prev ? 0 : 0.2), 10 + i), old: prev && !same ? rowPlan(prev, null, -9, 10 + i - 1) : null, oldT: e[0] };
}
function counterPlan(i, j) { const steps = COUNTER[i][2]; return rowPlan(steps[j][1], j > 0 ? steps[j - 1][1] : null, steps[j][0], 40 + i * 10 + j); }

// ---------- per-frame update ----------
export function updateOverlay(t) {
  initOverlay.grain && initOverlay.grain(Math.round(t * 30));
  let dg = 0; for (const [a, b, m] of DREAM) dg = Math.max(dg, Math.min(range(t, a, a + 0.35), 1 - range(t, b - 0.2, b)) * m);
  $('dream').style.opacity = dg;
  // before/after wipe
  const wk = easeInOut(range(t, WIPE[0], WIPE[1])), wOn = t > 20.5 && t < 23.0, x = 1080 * wk;
  $('wipe').style.opacity = wOn ? Math.min(range(t, 20.55, 20.8), 1 - range(t, 22.75, 23.0)) : 0;
  $('wipeLine').style.left = x + 'px'; $('wipeLine').style.opacity = t > WIPE[0] - 0.05 && t < WIPE[1] + 0.05 ? 1 : 0;
  $('wtA').style.opacity = 1 - range(x, 1080 - 380, 1080 - 300); $('wtB').style.opacity = range(x, 300, 380);
  // header
  let hi = -1; HEADER.forEach((e, j) => { if (t >= e[0]) hi = j; });
  const hdr = $('hdr');
  if (hi < 0) hdr.style.opacity = 0;
  else if (!HEADER[hi][1]) hdr.style.opacity = 1 - range(t, HEADER[hi][0], HEADER[hi][0] + 0.35);
  else {
    const e = HEADER[hi], prev = HEADER[hi - 1], first = !prev || !prev[1];
    if (H.key !== hi) {
      const oldH1 = $('h1t').textContent; H.key = hi; H.plans = headerPlans(hi);
      H.T = buildRow($('h2'), H.plans.P); H.oldT = H.plans.old ? buildRow($('h2old'), H.plans.old) : ($('h2old').innerHTML = '', null);
      $('h1t').textContent = e[1]; H.h1New = oldH1 !== e[1] && !first;
    }
    const k = easeOut(range(t, e[0], e[0] + 0.5));
    hdr.style.opacity = first ? k : 1; hdr.style.transform = `translateY(${first ? (1 - k) * -12 : 0}px)`;
    $('h1').style.opacity = H.h1New ? easeOut(range(t, e[0], e[0] + 0.4)) : 1;
    rowSet(H.T, H.plans.P, t);
    if (H.oldT) H.oldT.forEach((x, j) => { if (!x) return; const k2 = clamp((t - H.plans.oldT - j * 0.03) / FALL); x.nb.style.opacity = 1 - k2 * k2; x.nb.style.transform = `translateY(${70 * k2 * k2}px) rotate(${+x.nb.dataset.rot + (j % 2 ? 12 : -12) * k2}deg)`; });
  }
  // counter
  let ci = -1; COUNTER.forEach((e, j) => { if (t >= e[0]) ci = j; });
  const ctr = $('ctr');
  if (ci < 0) ctr.style.opacity = 0;
  else if (!COUNTER[ci][2]) ctr.style.opacity = 1 - range(t, COUNTER[ci][0], COUNTER[ci][0] + 0.35);
  else {
    const e = COUNTER[ci], k = easeOut(range(t, e[0], e[0] + 0.4));
    ctr.style.opacity = k; ctr.style.transform = `translateX(${(1 - k) * -16}px)`;
    let sj = 0; e[2].forEach((s, j) => { if (t >= s[0] - 0.06) sj = j; });
    if (C.key !== ci) { C.key = ci; C.step = null; $('clabT').textContent = e[1]; $('cunit').textContent = e[3]; $('csub').textContent = e[4]; }
    if (C.step !== sj) { C.step = sj; C.P = counterPlan(ci, sj); C.T = buildRow($('cnum'), C.P); }
    rowSet(C.T, C.P, t);
    $('cunit').style.opacity = easeOut(range(t, e[0] + 0.3, e[0] + 0.7));
    $('crule').style.transform = `scaleX(${easeOut(range(t, e[0] + 0.1, e[0] + 0.7))})`;
    $('csub').style.opacity = easeOut(range(t, e[0] + 0.35, e[0] + 0.85));
  }
  // info card
  const cd = CARDS.find(p => t >= p.a && t < p.b), card = $('card');
  if (!cd) card.style.opacity = 0;
  else {
    if (cardKey !== cd.a) {
      cardKey = cd.a; card.className = 'layer ' + cd.kind; $('cA').textContent = cd.band; $('cT').textContent = cd.title; $('cN').textContent = cd.note;
      $('sT').textContent = cd.stamp ? cd.stamp[0] : ''; $('cband').querySelector('.tw').style.display = cd.kind === 'clip' ? 'none' : '';
      $('cF').innerHTML = cd.fields.map(([l, v]) => `<div class="fld"><div class="fl">${l}</div><div class="fv">${v}</div></div>`).join(''); $('cF').style.display = cd.fields.length ? '' : 'none';
      card.style.left = cd.side === 'left' ? '50px' : ''; card.style.right = cd.side === 'right' ? '50px' : '';
    }
    const k = easeOut(range(t, cd.a, cd.a + 0.4)), o = range(t, cd.b - 0.3, cd.b), tilt = cd.side === 'left' ? -1.4 : 1.4;
    card.style.opacity = k * (1 - o); card.style.transform = `translateY(${(1 - k) * 26}px) rotate(${tilt * (0.6 + 0.4 * (1 - k))}deg)`;
    $('cF').querySelectorAll('.fld').forEach((f, j) => { const a = easeOut(range(t, cd.a + 0.25 + j * 0.12, cd.a + 0.55 + j * 0.12)); f.style.opacity = a; f.style.transform = `translateY(${(1 - a) * 8}px)`; });
    $('cN').style.opacity = easeOut(range(t, cd.a + 0.5, cd.a + 0.9));
    const seal = $('seal');
    if (cd.seal) { const sk = range(t, cd.seal, cd.seal + 0.12); seal.style.opacity = t < cd.seal ? 0 : Math.min(1, sk * 1.5); seal.style.transform = `rotate(-12deg) scale(${1 + (1 - easeOut(sk)) * 0.9})`; } else seal.style.opacity = 0;
    const st = $('stamp');
    if (cd.stamp) { const ts = cd.stamp[1], sk = range(t, ts, ts + 0.11); st.style.opacity = t < ts ? 0 : 0.9 * Math.min(1, sk * 1.6); st.style.transform = `rotate(-11deg) scale(${1 + (1 - easeOut(sk)) * 1.3})`; } else st.style.opacity = 0;
    const hit = cd.seal || (cd.stamp && cd.stamp[1]); const shake = hit && t >= hit && t < hit + 0.25 ? Math.sin((t - hit) * 90) * (1 - (t - hit) / 0.25) * 2.5 : 0;
    $('cbody').style.transform = `translate(${shake}px, ${Math.abs(shake) * 0.6}px)`;
  }
  updateCaptions(t);
  // end card
  const [ea, eb] = END, ek = easeOut(range(t, ea, ea + 0.6));
  $('endbg').style.opacity = ek * 0.86;
  const end = $('end'); end.style.opacity = ek;
  end.querySelectorAll('.rule i').forEach(i => i.style.transform = `scaleX(${easeOut(range(t, ea + 0.2, ea + 1.0))})`);
  $('eA').style.opacity = easeOut(range(t, ea + 0.15, ea + 0.6));
  rowSet(E.T, E.P, t);
  $('eC').style.opacity = easeOut(range(t, ea + 0.85, ea + 1.35)); $('eD').style.opacity = easeOut(range(t, ea + 1.15, ea + 1.7)) * 0.9;
  $('black').style.opacity = range(t, eb - 0.4, eb - 0.04);
}

// sound cues for the mix
export function overlayEvents() {
  const ev = [];
  HEADER.forEach((e, i) => { if (e[2]) { const h = headerPlans(i); landTimes(h.P).forEach(x => ev.push(['clack', x])); if (h.old) ev.push(['tumble', h.oldT]); } });
  COUNTER.forEach((e, i) => { if (e[2]) { e[2].forEach((s, j) => landTimes(counterPlan(i, j)).forEach(x => ev.push(['clack', x]))); ev.push(['hdr', e[0]]); } });
  landTimes(rowPlan(endText, null, END[0] + 0.45, 99)).forEach(x => ev.push(['clack', x]));
  for (const c of CAPS) ev.push(['card', c.s]);
  for (const p of CARDS) { ev.push(['paper', p.a]); if (p.seal) ev.push(['seal', p.seal]); if (p.stamp) ev.push(['stamp', p.stamp[1]]); }
  ev.push(['wipe', WIPE[0]]);
  ev.push(['end', END[0] + 0.1]);
  return ev.sort((a, b) => a[1] - b[1]);
}

// Typewriter overlays: a typed header tag, an odometer counter card, typed caption cards with highlighter sweeps, ink stamps.
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const range = (t, a, b) => clamp((t - a) / (b - a));
const easeOut = k => 1 - Math.pow(1 - k, 3);
const backOut = k => { const c = 1.9; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };

// ---------- schedules ----------
export const HEADER = [
  [0.0, 'WESTERN AUSTRALIA', 'A TRUE STORY'],
  [8.45, 'CAMPION, WESTERN AUSTRALIA', '1932'],
  [22.15, 'OFFICE OF THE', 'MINISTER FOR DEFENCE'],
  [26.3, 'CAMPION, WESTERN AUSTRALIA', '2 NOVEMBER 1932'],
  [37.45, 'CAMPION, WESTERN AUSTRALIA', '10 DECEMBER 1932'],
  [41.75, null, null],
];
export const COUNTER = [
  [8.45, 'EMUS ON THE MOVE', 'estimated, Campion district', t => 20000 * easeOut(range(t, 10.8, 14.9))],
  [24.4, 'AMMUNITION', '2 Lewis guns, 3 soldiers', t => 10000 - 47 * range(t, 31.15, 32.27) - (9953 - 4800) * range(t, 34.25, 37.3) - (4800 - 140) * range(t, 37.5, 40.9)],
  [41.2, 'ROUNDS FIRED', "for 986 emus, by the Army's own count", () => 9860],
  [45.6, null],
];
export const TITLE = [[0.12, 3.95, ''], [45.85, 99, 'WESTERN AUSTRALIA · NOV – DEC 1932']];
export const STAMPS = [[25.62, 26.22, 'APPROVED'], [40.96, 41.72, 'OPERATION<br>CALLED OFF']];
export const TYPE_RATE = 30; // characters per second for headers and titles

// ---------- typed text helper ----------
function typer(el) {
  let text = null, spans = [], caret = document.createElement('span'), shown = -1;
  caret.className = 'caret';
  return {
    set(t) { if (t === text) return; text = t; el.innerHTML = ''; spans = [...(t || '')].map(c => { const s = document.createElement('span'); s.className = 'ch'; s.textContent = c; el.appendChild(s); return s; }); shown = -1; },
    show(n, withCaret, blinkOn) {
      n = Math.max(0, Math.min(spans.length, n));
      if (n !== shown) { spans.forEach((s, i) => s.classList.toggle('on', i < n)); shown = n; }
      if (withCaret) { (spans[n] ? el.insertBefore(caret, spans[n]) : el.appendChild(caret)); caret.style.opacity = blinkOn ? 1 : 0; }
      else if (caret.parentNode) caret.remove();
    },
    get length() { return spans.length; },
  };
}
const hdr1 = typer($('h1')), hdr2 = typer($('h2')), t1 = typer($('t1')), t2 = typer($('t2'));

// ---------- odometer ----------
const odo = $('odo'), wheels = [];
for (let i = 4; i >= 0; i--) {
  const w = document.createElement('div'); w.className = 'wheel'; const s = document.createElement('div'); s.className = 'strip';
  for (let d = 0; d <= 10; d++) { const c = document.createElement('div'); c.textContent = d % 10; s.appendChild(c); }
  w.appendChild(s); odo.appendChild(w); wheels[i] = { w, s };
  if (i === 3) { const c = document.createElement('div'); c.className = 'comma'; c.textContent = ','; odo.appendChild(c); }
}
function setOdo(v) {
  v = Math.max(0, v);
  let lead = true;
  for (let k = 4; k >= 0; k--) {
    const p = Math.pow(10, k);
    let pos;
    if (k === 0) pos = v % 10;
    else { const below = v % p; pos = Math.floor(v / p) % 10 + clamp(below - (p - 1)); }
    wheels[k].s.style.transform = `translateY(${-pos * 76}px)`;
    const digit = Math.floor(v / p) % 10;
    if (digit !== 0 || k === 0) lead = false;
    wheels[k].w.classList.toggle('dim', lead);
  }
}

// ---------- captions ----------
let CAPS = [], capIdx = -2, capWords = [];
export function setCaptions(c) { CAPS = c; }
function buildCard(c) {
  const card = $('capcard'); card.innerHTML = ''; capWords = [];
  c.words.forEach((w, i) => {
    const el = document.createElement('span'); el.className = 'w' + (w.k ? ' k' : '');
    const hl = document.createElement('span'); hl.className = 'hl'; const tx = document.createElement('span'); tx.className = 'tx';
    const chars = [...w.w].map(ch => { const s = document.createElement('span'); s.className = 'ch'; s.textContent = ch; tx.appendChild(s); return s; });
    el.appendChild(hl); el.appendChild(tx); card.appendChild(el);
    const next = c.words[i + 1] ? c.words[i + 1].s : w.e;
    const dur = Math.max(0.12, Math.min(0.34, (next - w.s) * 0.8));
    capWords.push({ ...w, el, hl, chars, dur });
  });
  card.style.transform = `rotate(${(CAPS.indexOf(c) % 2 ? 1 : -1) * 0.9}deg)`;
}
function updateCaptions(t) {
  const i = CAPS.findIndex(c => t >= c.s && t < c.e);
  const card = $('capcard');
  if (i !== capIdx) { capIdx = i; if (i >= 0) buildCard(CAPS[i]); }
  if (i < 0) { card.style.opacity = 0; return; }
  const c = CAPS[i], k = easeOut(range(t, c.s, c.s + 0.14));
  card.style.opacity = k; card.style.translate = `0 ${(1 - k) * 26}px`;
  for (const w of capWords) {
    const n = Math.floor(range(t, w.s, w.s + w.dur) * w.chars.length + 1e-6) + (t >= w.s + w.dur ? w.chars.length : 0);
    w.chars.forEach((s, j) => s.classList.toggle('on', j < n));
    if (w.k) w.hl.style.transform = `scaleX(${easeOut(range(t, w.s + w.dur * 0.5, w.s + w.dur * 0.5 + 0.2))})`;
  }
}

// ---------- per-frame update ----------
export function updateOverlay(t) {
  // header
  let h = HEADER[0]; for (const e of HEADER) if (t >= e[0]) h = e;
  const hdr = $('hdr');
  if (!h[1]) hdr.style.opacity = 1 - range(t, h[0], h[0] + 0.25);
  else {
    hdr.style.opacity = easeOut(range(t, h[0] === 0 ? 1.15 : h[0], (h[0] === 0 ? 1.15 : h[0]) + 0.2));
    hdr1.set(h[1]); hdr2.set(h[2]);
    const typed = Math.floor((t - h[0] - (h[0] === 0 ? 1.15 : 0.05)) * TYPE_RATE);
    hdr1.show(typed, false); hdr2.show(typed - hdr1.length, typed >= hdr1.length, Math.floor(t * 2.2) % 2 === 0 || typed < hdr1.length + hdr2.length);
  }
  // counter card (flips when its meaning changes)
  let ci = -1; COUNTER.forEach((e, j) => { if (t >= e[0]) ci = j; });
  const ctr = $('ctr');
  if (ci < 0 || !COUNTER[ci][1]) ctr.style.opacity = ci < 0 ? 0 : 1 - range(t, COUNTER[ci][0], COUNTER[ci][0] + 0.25);
  else {
    const e = COUNTER[ci], prev = COUNTER[ci - 1];
    const flip = range(t, e[0] - 0.16, e[0] + 0.16);
    const showPrev = prev && prev[1] && t < e[0];
    const src = showPrev ? prev : e;
    $('clab').textContent = src[1]; $('csub').textContent = src[2]; setOdo(src[3](t));
    const ang = prev && prev[1] ? (flip < 0.5 ? flip * 2 * 90 : (1 - flip) * 2 * 90) : 0;
    ctr.style.transform = `perspective(900px) rotateX(${ang}deg)`;
    ctr.style.opacity = prev && prev[1] ? 1 : easeOut(range(t, e[0], e[0] + 0.25));
  }
  // title card
  const ti = TITLE.find(([a, b]) => t >= a - 0.01 && t < b), title = $('title');
  if (!ti) title.style.opacity = 0;
  else {
    const [a, b, sub] = ti;
    title.style.opacity = Math.min(easeOut(range(t, a, a + 0.15)), 1 - range(t, b - 0.3, b));
    title.style.translate = `0 ${(1 - easeOut(range(t, a, a + 0.25))) * 30 - range(t, b - 0.3, b) * 40}px`;
    t1.set('THE GREAT EMU WAR'); t2.set(sub);
    const n = Math.floor((t - a - 0.1) * 22);
    t1.show(n, n < t1.length + 4 && !sub, true); t2.show(n - t1.length - 3, n >= t1.length + 3 && !!sub, Math.floor(t * 2.2) % 2 === 0);
    const st = a + 0.1 + (t1.length + 2) / 22; // stamp lands right after the title is typed
    const ts = $('tstamp'), k = range(t, st, st + 0.13);
    ts.style.opacity = t < st ? 0 : 0.92; ts.style.transform = `rotate(-11deg) scale(${t < st ? 1.8 : 1 + 0.8 * (1 - easeOut(k))})`;
  }
  // big ink stamps
  const sp = STAMPS.find(([a, b]) => t >= a && t < b), bs = $('bstamp');
  if (!sp) bs.style.opacity = 0;
  else {
    const [a, b, txt] = sp; if (bs.dataset.txt !== txt) { bs.innerHTML = txt; bs.dataset.txt = txt; }
    const k = range(t, a, a + 0.13);
    bs.style.opacity = 0.93 * (1 - range(t, b - 0.18, b)); bs.style.transform = `rotate(-9deg) scale(${1 + 0.9 * (1 - easeOut(k))})`;
  }
  updateCaptions(t);
}
// events for the sound mix (typing clicks, stamps, flips)
export function overlayEvents() {
  const ev = [];
  for (const [t0, a, b] of HEADER) if (a) { const n = a.length + b.length, st = t0 + (t0 === 0 ? 1.15 : 0.05); for (let i = 0; i < n; i++) if ((a + b)[i] !== ' ') ev.push(['key', st + i / TYPE_RATE]); }
  for (const [a, , sub] of TITLE) { const L = 'THE GREAT EMU WAR'.length; for (let i = 0; i < L; i++) if ('THE GREAT EMU WAR'[i] !== ' ') ev.push(['keyL', a + 0.1 + i / 22]); ev.push(['stamp', a + 0.1 + (L + 2) / 22]); for (let i = 0; i < sub.length; i++) if (sub[i] !== ' ') ev.push(['key', a + 0.1 + (L + 3 + i) / 22]); }
  for (const [a] of STAMPS) ev.push(['stampBig', a]);
  for (const e of COUNTER.slice(1)) if (e[1]) ev.push(['flip', e[0] - 0.1]);
  for (const c of CAPS) for (let i = 0; i < c.words.length; i++) { const w = c.words[i], next = c.words[i + 1] ? c.words[i + 1].s : w.e, dur = Math.max(0.12, Math.min(0.34, (next - w.s) * 0.8)); for (let j = 0; j < w.w.length; j++) ev.push(['keySoft', w.s + (j / w.w.length) * dur]); }
  return ev;
}

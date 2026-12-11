# MH370 documentary short: original score + sound design + ambience, mixed under the narration.
# Everything is synthesized from scratch with numpy (no samples, no third-party music). Output: mix_raw.wav
import numpy as np, json, subprocess

SR = 44100
DUR = 70.4
N = int(DUR * SR)
rng = np.random.default_rng(370)

def load(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

# ---------------- DSP helpers ----------------
def tt(n): return np.arange(n) / SR
def nz(n): return rng.standard_normal(n)
def filt(x, lo=None, hi=None, order=4):
    n = len(x); m = 1 << int(np.ceil(np.log2(n + 1)))
    X = np.fft.rfft(x, m); f = np.fft.rfftfreq(m, 1 / SR); g = np.ones_like(f)
    if hi: g /= np.sqrt(1 + (f / hi) ** (2 * order))
    if lo: g *= 1 - 1 / np.sqrt(1 + (f / lo) ** (2 * order))
    return np.fft.irfft(X * g, m)[:n]
def norm(x, p=1.0): return x * (p / (np.abs(x).max() + 1e-9))
def seg(n, a=0.01, r=0.05):
    e = np.ones(n); A = min(n, max(1, int(a * SR))); R = min(n, max(1, int(r * SR)))
    e[:A] *= np.linspace(0, 1, A); e[-R:] *= np.linspace(1, 0, R); return e
def pan_st(x, p):
    th = (p + 1) * np.pi / 4; return np.stack([x * np.cos(th), x * np.sin(th)])
class Bus:
    def __init__(s): s.y = np.zeros((2, N))
    def add(s, x, at, gain=1.0, pan=0.0):
        i = int(round(at * SR))
        if i >= N or len(x) == 0: return
        if i < 0: x = x[-i:] if x.ndim == 1 else x[:, -i:]; i = 0
        st = pan_st(x, pan) if x.ndim == 1 else x
        L = min(st.shape[1], N - i); s.y[:, i:i + L] += gain * st[:, :L]
def reverb(y, length=2.4, mix=0.25, seed=3, lo=150, hi=7000):
    r = np.random.default_rng(seed); n = int(length * SR); t = tt(n); out = np.zeros_like(y)
    for c in range(2):
        ir = r.standard_normal(n) * np.exp(-t * 6.9 / length); ir = filt(ir, lo, hi); ir[:int(0.02 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum())
        m = 1 << int(np.ceil(np.log2(y.shape[1] + n)))
        out[c] = np.fft.irfft(np.fft.rfft(y[c], m) * np.fft.rfft(ir, m), m)[:y.shape[1]]
    return y + mix * out
def env_pts(pts, n=N):
    """piecewise-linear envelope from [(time, value), ...]"""
    ts, vs = zip(*pts); return np.interp(tt(n), ts, vs)

# ---------------- instruments ----------------
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
FLAT = {'Db': 'C#', 'Eb': 'D#', 'Gb': 'F#', 'Ab': 'G#', 'Bb': 'A#'}
def hz(name):
    p, o = name[:-1], int(name[-1]); p = FLAT.get(p, p)
    return 440.0 * 2 ** ((12 * (o + 1) + NOTE[p] - 69) / 12)

def piano(f, dur=2.5, vel=0.7):
    n = int(dur * SR); t = tt(n); x = np.zeros(n); B = 0.00035
    bright = 0.5 + 0.5 * vel
    for k in range(1, 10):
        fk = f * k * np.sqrt(1 + B * k * k)
        if fk > 12000: break
        a = (1 / k ** 1.25) * (bright ** (k - 1) if k > 1 else 1)
        d = (0.7 + 0.45 * k) * (f / 260) ** 0.45
        for det in (-0.0007, 0.0007): x += 0.5 * a * np.sin(2 * np.pi * fk * (1 + det) * t + rng.uniform(0, 6.28)) * np.exp(-t * d)
    ham = filt(nz(int(0.02 * SR)), 800, 5000) * np.exp(-tt(int(0.02 * SR)) * 300) * 0.25
    x[:len(ham)] += ham
    return vel * x * np.minimum(1, t / 0.003) * seg(n, 0.001, 0.3)
def strings(notes, dur, vel=1.0, att=0.8, rel=1.0, bright=1600, vib=0.004):
    n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for nm in notes:
        f = hz(nm) if isinstance(nm, str) else nm
        for det in (-0.005, -0.0015, 0.0018, 0.0052):
            v = 1 + vib * np.sin(2 * np.pi * (4.6 + det * 200) * t + rng.uniform(0, 6))
            ph = np.cumsum(f * (1 + det) * v) / SR
            x += 2 * (ph % 1) - 1
    x = filt(x, 70, bright, 2)
    e = np.minimum(1, t / att) * np.minimum(1, np.maximum(0, (dur - t) / rel))
    return vel * norm(x) * e
def pad(notes, dur, vel=1.0, att=1.5, rel=1.5):  # softer, darker pad (sine + triangle)
    n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for nm in notes:
        f = hz(nm) if isinstance(nm, str) else nm
        for det in (-0.003, 0.003):
            ph = 2 * np.pi * f * (1 + det) * t + rng.uniform(0, 6)
            x += np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    e = np.minimum(1, t / att) * np.minimum(1, np.maximum(0, (dur - t) / rel)) * (1 + 0.12 * np.sin(2 * np.pi * 0.23 * t))
    return vel * norm(x) * e
def pluck(f, dur=0.6, bright=0.4, decay=0.994):
    n = int(dur * SR); P = max(2, int(round(SR / f))); y = np.zeros(n + P + 1)
    burst = filt(nz(P + 1), None, 900 + 5000 * bright, 2); y[:P + 1] = burst / (np.abs(burst).max() + 1e-9)
    s = P + 1
    while s < len(y):
        e = min(s + P, len(y)); k = e - s
        y[s:e] = decay * 0.5 * (y[s - P:s - P + k] + y[s - P - 1:s - P - 1 + k]); s = e
    return filt(y[:n] * seg(n, 0.001, 0.08), 40, None, 2)
def bell(f, dur=2.5, vel=1.0):
    n = int(dur * SR); t = tt(n)
    x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for m, a, d in [(1, 1, 1.6), (2.0, 0.3, 3), (3.01, 0.18, 5), (4.17, 0.1, 8), (5.43, 0.06, 11)])
    return vel * x * np.minimum(1, t / 0.002)
def boom(dur=3.0, vel=1.0, f0=58, f1=28):  # cinematic low impact
    n = int(dur * SR); t = tt(n); f = f1 + (f0 - f1) * np.exp(-t * 3.5)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
    x += 0.35 * filt(nz(n), 40, 400) * np.exp(-t * 4)
    x += 0.12 * filt(nz(n), 1500, 7000) * np.exp(-t * 18)
    return vel * norm(x) * np.minimum(1, t / 0.004)
def timp(f=hz('D2'), vel=1.0, dur=1.6):
    n = int(dur * SR); t = tt(n); ff = f * (1 + 0.05 * np.exp(-t * 20))
    x = np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t * 2.2) + 0.5 * np.sin(2 * np.pi * np.cumsum(ff * 1.5) / SR) * np.exp(-t * 3.5)
    x += 0.3 * filt(nz(n), 100, 1200) * np.exp(-t * 25)
    return vel * norm(x) * np.minimum(1, t / 0.002)
def tom(vel=1.0, f0=95, dur=0.7):
    n = int(dur * SR); t = tt(n); f = f0 * (0.8 + 0.35 * np.exp(-t * 12))
    return vel * norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) + 0.2 * filt(nz(n), 200, 2500) * np.exp(-t * 30))
def riser(dur, vel=1.0, lo=300, hi=6000):
    n = int(dur * SR); t = tt(n); k = t / dur; x = np.zeros(n)
    bands = [(lo * (hi / lo) ** (i / 5), lo * (hi / lo) ** ((i + 1.4) / 5)) for i in range(5)]
    for i, (a, b) in enumerate(bands):
        w = np.clip(1 - np.abs(k * 4.4 - i) / 1.3, 0, 1)
        x += filt(nz(n), a, b) * w
    sw = np.sin(2 * np.pi * np.cumsum(110 * 2 ** (2.5 * k)) / SR) * 0.25
    return vel * norm(x + sw) * k ** 2.2
def rev_cymbal(dur=1.5, vel=1.0):
    n = int(dur * SR); t = tt(n); x = filt(nz(n), 3000, 13000) * np.exp(-t * 3.0)
    return vel * norm(x[::-1]) * seg(n, 0.01, 0.005)

# ---------------- SFX ----------------
def click(vel=1.0, dur=0.012, lo=1500, hi=9000):
    n = int(dur * SR); return vel * norm(filt(nz(n), lo, hi)) * np.exp(-tt(n) * (6 / dur))
def chime(f1, f2=None, vel=1.0):  # PA / seatbelt chime
    x = bell(f1, 1.6, 1.0)
    if f2: y = bell(f2, 1.8, 1.0); z = np.zeros(int(0.55 * SR) + len(y)); z[:len(x)] += x; z[int(0.55 * SR):] += y; x = z
    return vel * norm(filt(x, 200, 6000))
def murmur(dur, vel=1.0, seed=0, density=6):  # crowd walla: many band-limited "voices" with syllabic modulation
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for v in range(density):
        f0 = r.uniform(220, 900); b = filt(r.standard_normal(n), f0 * 0.6, f0 * 2.2, 2)
        syl = np.clip(np.sin(2 * np.pi * r.uniform(2.5, 5) * t + r.uniform(0, 6)) + r.uniform(-0.2, 0.4), 0, 1) * (0.5 + 0.5 * np.sin(2 * np.pi * r.uniform(0.1, 0.3) * t + r.uniform(0, 6)))
        x += b * syl
    return vel * norm(filt(x, 180, 3200))
def jet(dur, vol_pts, whine_pts=None, lp=2200):
    n = int(dur * SR); t = tt(n)
    roar = filt(nz(n), 60, lp, 2) + 0.5 * filt(nz(n), 30, 160)
    x = norm(roar)
    if whine_pts:
        wf = np.interp(t, *zip(*whine_pts)); x += 0.08 * np.sin(2 * np.pi * np.cumsum(wf) / SR) + 0.04 * np.sin(2 * np.pi * np.cumsum(wf * 1.98) / SR)
    return x * np.interp(t, *zip(*vol_pts))
def shutter(vel=1.0):
    a = click(1.0, 0.018, 1200, 8000); b = click(0.8, 0.025, 800, 6000); x = np.zeros(int(0.1 * SR)); x[:len(a)] += a; x[int(0.045 * SR):int(0.045 * SR) + len(b)] += b
    return vel * x
def flash_whine(vel=1.0, dur=0.5):
    n = int(dur * SR); t = tt(n); f = 3000 + 3500 * t / dur
    return vel * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / dur) ** 2 * 0.3
def squelch(dur=0.25, vel=1.0):
    n = int(dur * SR); t = tt(n); return vel * norm(filt(nz(n), 600, 3500)) * np.exp(-t * 10) * seg(n, 0.002, 0.02)
def hiss(dur, vel=1.0):
    n = int(dur * SR); return vel * norm(filt(nz(n), 1200, 7000)) * seg(n, 0.01, 0.05)
def beep(f=1150, dur=0.07, vel=1.0):
    n = int(dur * SR); t = tt(n); return vel * np.sin(2 * np.pi * f * t) * seg(n, 0.003, 0.02)
def ping(f=1650, dur=1.6, vel=1.0, echo=0.35):  # sonar / satellite ping
    n = int(dur * SR); t = tt(n); x = np.sin(2 * np.pi * f * t) * np.exp(-t * 4.5) + 0.25 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * 9)
    x *= np.minimum(1, t / 0.004); d = int(0.32 * SR); y = x.copy(); y[d:] += echo * x[:-d]; y[2 * d:] += echo * 0.5 * x[:-2 * d]
    return vel * y
def waves(dur, vel=1.0, period=6.25, seed=5, lp=2500, phase=0.0, n_layers=3):
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    base = filt(r.standard_normal(n), 80, lp, 2); x = 0.35 * norm(base)
    for i in range(n_layers):
        ph = ((t / period) + phase + i / n_layers) % 1
        crash = np.clip(np.sin(np.pi * ph) ** 3, 0, 1)
        x += norm(filt(r.standard_normal(n), 300, 7000)) * crash * 0.5
    return vel * x
def pebbles(dur, vel=1.0, rate=180, seed=9):
    r = np.random.default_rng(seed); n = int(dur * SR); x = np.zeros(n); k = int(rate * dur)
    g = np.exp(-tt(int(0.006 * SR)) * 900)
    for _ in range(k):
        i = r.integers(0, n - len(g)); x[i:i + len(g)] += r.uniform(0.2, 1) * g * r.standard_normal(len(g))
    return vel * norm(filt(x, 1500, 9000))
def crunch(vel=1.0):  # footstep on pebbles
    n = int(0.12 * SR); t = tt(n)
    x = filt(nz(n), 900, 7000) * np.exp(-t * 35) + 0.5 * filt(nz(n), 100, 600) * np.exp(-t * 50)
    for _ in range(6):
        i = rng.integers(0, n // 2); x[i:i + 60] += rng.uniform(0.3, 1) * nz(60)
    return vel * norm(x)
def gull(vel=1.0, dur=0.45):
    n = int(dur * SR); t = tt(n); f = 1500 - 650 * t / dur + 120 * np.sin(2 * np.pi * 9 * t)
    ph = np.cumsum(f) / SR * 2 * np.pi; x = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)
    return vel * norm(filt(x, 600, 6000)) * np.sin(np.pi * t / dur) ** 0.7
def bubbles(dur, vel=1.0, rate=14):
    n = int(dur * SR); x = np.zeros(n)
    for _ in range(int(rate * dur)):
        m = int(rng.uniform(0.02, 0.06) * SR); tm = tt(m); f0 = rng.uniform(350, 1100)
        b = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 2.5 * tm / tm[-1])) / SR) * np.exp(-tm * 60)
        i = rng.integers(0, max(1, n - m)); x[i:i + m] += b * rng.uniform(0.3, 1)
    return vel * norm(x)
def whoosh(dur=0.5, vel=1.0):
    n = int(dur * SR); t = tt(n); k = t / dur
    x = filt(nz(n), 300, 4000) * np.sin(np.pi * k) ** 2
    return vel * norm(x)
def paper(vel=1.0, dur=0.3):
    n = int(dur * SR); t = tt(n); x = filt(nz(n), 1800, 9000) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t) ** 2) * np.sin(np.pi * t / dur) ** 1.5
    return vel * norm(x)
def flap(dur=0.5, vel=1.0, rate=38):
    n = int(dur * SR); x = np.zeros(n)
    for i in np.arange(0, dur - 0.02, 1 / rate):
        c = click(rng.uniform(0.5, 1), 0.01, 1000, 6000); j = int(i * SR); x[j:j + len(c)] += c
    return vel * x * seg(n, 0.02, 0.15)

# ================= SCORE =================
mus = Bus()
# --- 0.0-4.9  opening: mysterious, gentle (D minor) ---
mus.add(pad(['D3', 'A3', 'E4', 'F4'], 5.6, 1.0, 1.2, 1.2), 0.0, 0.32)
mus.add(boom(3.5, 1.0, 50, 26), 0.6, 0.55)
mus.add(piano(hz('D2'), 4.0, 0.7), 0.62, 0.35); mus.add(piano(hz('D3'), 4.0, 0.6), 0.62, 0.25)
for at, nm, v in [(1.4, 'A4', 0.5), (2.0, 'D5', 0.45), (2.6, 'F5', 0.5), (3.2, 'E5', 0.45), (3.8, 'D5', 0.42), (4.4, 'A4', 0.4)]:
    mus.add(piano(hz(nm), 2.6, v), at, 0.42, pan=0.15)
# --- 4.9-8.55 takeoff: lift ---
mus.add(strings(['Bb2', 'F3', 'D4'], 2.0, 1.0, 0.6, 0.7), 4.9, 0.22)
mus.add(strings(['F2', 'C3', 'A3', 'F4'], 2.3, 1.0, 0.5, 0.9), 6.6, 0.26)
for at, nm in [(5.0, 'D5'), (5.6, 'F5'), (6.2, 'A5'), (6.8, 'C6'), (7.4, 'A5'), (8.0, 'F5')]:
    mus.add(piano(hz(nm), 1.8, 0.4), at, 0.3, pan=-0.1)
# --- 8.55-15.15 the cabin: gentle ostinato, warm ---
PROG = [(8.55, ['D3', 'F3', 'A3'], 'D2'), (10.2, ['Bb2', 'D3', 'F3'], 'Bb1'), (11.9, ['F2', 'A2', 'C3'], 'F1'), (13.5, ['C3', 'E3', 'G3'], 'C2')]
ARP = {'D2': ['D4', 'A4', 'F5', 'A4'], 'Bb1': ['D4', 'F4', 'Bb4', 'F4'], 'F1': ['C4', 'F4', 'A4', 'F4'], 'C2': ['C4', 'E4', 'G4', 'E4']}
E8 = 60 / 84 / 2
for i, (at, ch, bs) in enumerate(PROG):
    end = PROG[i + 1][0] if i + 1 < len(PROG) else 15.15
    mus.add(pad(ch, end - at + 0.8, 1.0, 0.4, 0.8), at, 0.2)
    mus.add(piano(hz(bs), 2.5, 0.6), at, 0.28)
    k = 0
    for x in np.arange(at, end - 0.05, E8):
        mus.add(piano(hz(ARP[bs][k % 4]), 1.2, 0.35 + 0.08 * (k % 4 == 0)), x, 0.26, pan=0.2 * np.sin(k)); k += 1
# --- 15.15-18.9 tension builds to the disappearance ---
mus.add(strings(['D3', 'A3', 'D4'], 3.9, 1.0, 1.5, 0.2), 15.15, 0.25)
mus.add(strings(['Eb4', 'D5'], 2.9, 1.0, 2.0, 0.15), 16.0, 0.12)
mus.add(riser(3.6, 1.0, 200, 5000), 15.3, 0.16)
mus.add(rev_cymbal(1.6, 1.0), 17.32, 0.16)
for x in np.arange(15.2, 17.6, E8 * 2): mus.add(piano(hz('D3'), 0.9, 0.35), x, 0.18)
# 18.92  "disappeared": a low hit, then almost nothing
HIT = 18.95
mus.add(boom(4.0, 1.0, 60, 25), HIT, 0.9)
mus.add(piano(hz('D1'), 4.5, 0.9), HIT, 0.4); mus.add(piano(hz('D2'), 4.5, 0.8), HIT, 0.3)
mus.add(pad([hz('A5'), hz('Bb5')], 3.0, 1.0, 0.8, 1.2), HIT + 0.3, 0.05)          # thin eerie cluster
mus.add(pad(['D2'], 3.0, 1.0, 0.5, 1.0), HIT + 0.2, 0.18)
# --- 21.6-34.25 control room / no call / press: suspense ostinato ---
E = 60 / 100 / 2
PAT = ['D2', 'D2', 'D3', 'D2', 'Eb2', 'D2', 'D3', 'C2']
pul = env_pts([(21.6, 0), (22.0, 0.75), (25.6, 0.85), (27.9, 1.25), (28.55, 0.55), (31.0, 0.7), (34.0, 0.55), (34.25, 0)])
for i, x in enumerate(np.arange(21.6, 34.2, E)):
    v = pul[int(x * SR)]
    mus.add(pluck(hz(PAT[i % 8]), 0.45, 0.35), x, 0.42 * v, pan=-0.15)
    if i % 2 == 1: mus.add(click(0.5, 0.01, 4000, 12000), x, 0.05 * v, pan=0.4)
SUSP = [(21.6, ['D3', 'A3', 'D4']), (24.0, ['D3', 'Bb3', 'D4']), (25.7, ['D3', 'G3', 'Bb3']), (27.0, ['C#3', 'E3', 'A3', 'Bb3'])]
for i, (at, ch) in enumerate(SUSP):
    end = SUSP[i + 1][0] if i + 1 < len(SUSP) else 28.4
    mus.add(strings(ch, end - at + 0.6, 1.0, 0.7, 0.6, 1300), at, 0.2)
mus.add(riser(1.8, 1.0, 250, 4000), 26.2, 0.14)
for x in [26.6, 26.9, 27.2, 27.4, 27.55, 27.7]: mus.add(timp(hz('D2'), 0.6 + 0.08 * (x - 26.6)), x, 0.22)
mus.add(boom(3.0, 1.0, 55, 28), 28.0, 0.55); mus.add(timp(hz('D2'), 1.0, 2.0), 28.0, 0.45)
mus.add(strings(['D2', 'A2', 'D3', 'F3'], 3.4, 1.0, 0.05, 2.0, 1800), 28.0, 0.22)
mus.add(pad(['D2', 'A2'], 6.0, 1.0, 1.0, 1.0), 28.4, 0.16)
mus.add(pad([hz('E5'), hz('F5')], 2.4, 1.0, 0.8, 1.0), 29.0, 0.035)
# --- 34.25-37.1 families: emotional piano and strings ---
FAMP = [(34.25, ['Bb2', 'F3', 'D4'], 'Bb1', 'D5'), (35.0, ['F2', 'C3', 'A3'], 'F1', 'C5'), (35.75, ['G2', 'D3', 'Bb3'], 'G1', 'Bb4'), (36.45, ['D2', 'A2', 'F3'], 'D2', 'A4')]
for i, (at, ch, bs, mel) in enumerate(FAMP):
    end = FAMP[i + 1][0] if i + 1 < len(FAMP) else 37.25
    mus.add(strings(ch, end - at + 0.7, 1.0, 0.35, 0.6, 1400), at, 0.22)
    mus.add(piano(hz(bs), 2.5, 0.6), at, 0.3)
    mus.add(piano(hz(mel), 2.2, 0.55), at + 0.02, 0.36, pan=0.1)
    mus.add(piano(hz(mel) * 0.5 * 2 ** (7 / 12), 1.4, 0.3), at + 0.36, 0.2, pan=0.1)
# --- 37.1-39.75 the search begins: determined build ---
SRCH = [(37.1, ['Bb2', 'D3', 'F3'], 'Bb1'), (37.75, ['C3', 'E3', 'G3'], 'C2'), (38.4, ['D3', 'F3', 'A3'], 'D2'), (39.05, ['C3', 'F3', 'A3'], 'F1')]
for i, (at, ch, bs) in enumerate(SRCH):
    end = SRCH[i + 1][0] if i + 1 < len(SRCH) else 39.8
    for x in np.arange(at, end - 0.02, 0.1625): mus.add(strings(ch, 0.2, 1.0, 0.01, 0.12, 2400), x, 0.11)
    mus.add(timp(hz(bs) * 2, 0.8, 1.0), at, 0.25)
for x, v in [(37.1, 0.6), (37.425, 0.4), (37.75, 0.6), (38.07, 0.4), (38.4, 0.7), (38.72, 0.45), (38.89, 0.45), (39.05, 0.8), (39.37, 0.5), (39.53, 0.55)]:
    mus.add(tom(v, 90), x, 0.22, pan=-0.2)
# --- 39.75-46.65 satellite and map: ethereal, mysterious ---
mus.add(pad(['D3', 'A3', 'E4', 'F4', 'C5'], 7.3, 1.0, 0.6, 1.2), 39.7, 0.2)
ARPS = ['D5', 'A5', 'E6', 'F5', 'C6', 'A5', 'E5', 'F5']
for i, x in enumerate(np.arange(39.85, 46.5, 0.1875)):
    mus.add(bell(hz(ARPS[i % 8]), 1.2, 0.5 + 0.2 * (i % 4 == 0)), x, 0.05, pan=0.5 * np.sin(i * 0.7))
MAPC = [(42.9, ['Bb2', 'F3', 'D4']), (43.85, ['G2', 'D3', 'Bb3']), (44.8, ['A2', 'E3', 'A3']), (45.7, ['A2', 'C#3', 'E3', 'A3'])]
for i, (at, ch) in enumerate(MAPC):
    end = MAPC[i + 1][0] if i + 1 < len(MAPC) else 46.7
    mus.add(strings(ch, end - at + 0.6, 1.0, 0.5, 0.5, 1500), at, 0.2 + 0.03 * i)
mus.add(riser(1.4, 1.0, 300, 6000), 45.3, 0.12)
# --- 46.65-50.7 years of searching: dramatic ---
mus.add(boom(2.5, 1.0, 60, 30), 46.68, 0.5)
STRM = [(46.65, ['D2', 'A2', 'D3', 'F3'], 'D2'), (47.65, ['Bb1', 'F2', 'Bb2', 'D3'], 'Bb1'), (48.65, ['G1', 'D2', 'G2', 'Bb2'], 'G1'), (49.65, ['A1', 'E2', 'A2', 'C#3'], 'A1')]
for i, (at, ch, bs) in enumerate(STRM):
    mus.add(strings(ch, 1.25, 1.0, 0.05, 0.3, 2000), at, 0.24)
    mus.add(timp(hz(bs) * 2, 0.9, 1.2), at, 0.32)
    for j, x in enumerate(np.arange(at, at + 1.0, 0.25)): mus.add(tom(0.5 + 0.3 * (j == 0), 80 if j % 2 else 105), x + 0.125 * (j == 3), 0.2, pan=0.2 * (-1) ** j)
mus.add(rev_cymbal(1.2, 1.0), 49.55, 0.14)
# --- 50.7-56.6 the debris: poignant, a little light ---
mus.add(bell(hz('A5'), 3.0, 0.8), 50.72, 0.12)
DEB = [(50.72, ['F2', 'C3', 'A3'], 'F1', ['A4', 'C5', 'F5']), (52.2, ['C2', 'G2', 'E3'], 'C2', ['G4', 'C5', 'E5']), (53.15, ['D2', 'A2', 'F3'], 'D2', ['A4', 'D5', 'F5']), (54.9, ['Bb1', 'F2', 'D3'], 'Bb1', ['F4', 'Bb4', 'D5'])]
for i, (at, ch, bs, arp) in enumerate(DEB):
    end = DEB[i + 1][0] if i + 1 < len(DEB) else 56.7
    mus.add(strings(ch, end - at + 0.8, 1.0, 0.5, 0.7, 1300), at, 0.18)
    mus.add(piano(hz(bs), 3.0, 0.55), at, 0.28)
    for j, x in enumerate(np.arange(at + 0.2, end - 0.1, 0.36)): mus.add(piano(hz(arp[j % 3]), 1.4, 0.38), x, 0.24, pan=0.15)
# --- 56.6-59.35 the main wreckage remained missing: dark ---
mus.add(pad(['D1', 'D2', 'A2'], 3.4, 1.0, 0.6, 1.0), 56.6, 0.3)
mus.add(pad([hz('Eb4'), hz('D4')], 2.8, 1.0, 1.0, 0.8), 56.8, 0.06)
mus.add(piano(hz('D2'), 3.0, 0.6), 56.62, 0.3); mus.add(piano(hz('A1'), 3.0, 0.6), 57.9, 0.25)
mus.add(boom(3.0, 0.8, 45, 24), 58.5, 0.45)
# --- 59.35-64.35 a decade later: emotional ---
MEM = [(59.35, ['Bb2', 'F3', 'D4'], 'Bb1', ['D5', 'C5']), (60.6, ['F2', 'C3', 'A3'], 'F1', ['C5', 'A4']), (61.85, ['G2', 'D3', 'Bb3'], 'G1', ['Bb4', 'D5']), (63.1, ['D2', 'A2', 'F3'], 'D2', ['A4', 'F4'])]
for i, (at, ch, bs, mel) in enumerate(MEM):
    end = MEM[i + 1][0] if i + 1 < len(MEM) else 64.4
    mus.add(strings(ch, end - at + 0.9, 1.0, 0.5, 0.8, 1300), at, 0.22)
    mus.add(piano(hz(bs), 3.0, 0.55), at, 0.3)
    mus.add(piano(hz(mel[0]), 2.4, 0.5), at + 0.05, 0.34, pan=0.1); mus.add(piano(hz(mel[1]), 2.0, 0.42), at + 0.67, 0.3, pan=0.1)
# --- 64.35-70.4 the question, and the end card ---
mus.add(strings(['Bb2', 'F3', 'D4', 'A4'], 1.9, 1.0, 0.6, 0.5, 1500), 64.35, 0.22)
mus.add(strings(['C3', 'G3', 'E4', 'Bb4'], 1.6, 1.0, 0.4, 0.4, 1600), 65.95, 0.24)
mus.add(riser(1.5, 1.0, 300, 5000), 66.0, 0.1)
for at, nm in [(64.4, 'D5'), (64.85, 'C5'), (65.3, 'A4'), (66.0, 'E5'), (66.6, 'D5')]: mus.add(piano(hz(nm), 2.0, 0.45), at, 0.3, pan=0.1)
END = 67.6
mus.add(boom(3.5, 1.0, 52, 26), END, 0.55)
mus.add(strings(['D2', 'A2', 'D3', 'E3', 'F3', 'A3'], 3.2, 1.0, 0.25, 2.2, 1400), END, 0.28)
for nm in ['D2', 'A2', 'D3', 'F3', 'A3', 'E4']: mus.add(piano(hz(nm), 3.0, 0.55), END + 0.02 * ['D2', 'A2', 'D3', 'F3', 'A3', 'E4'].index(nm), 0.2)
mus.add(bell(hz('A5'), 2.8, 0.7), END + 0.6, 0.08)
music = reverb(mus.y, 2.8, 0.32)
# per-section balance (dB): lift the quiet moods, trim the big hit
SECT = [(0, 0), (4.8, 0), (5.1, 4), (8.4, 4), (8.7, 0), (15.0, 0), (15.3, 5), (18.85, 5), (19.0, -2), (21.4, -2), (21.7, 0), (39.6, 0), (39.9, 6), (46.5, 6), (46.8, 0), (50.6, 0), (50.8, 2), (56.5, 2), (56.7, 0), (59.2, 0), (59.5, 2), (64.2, 2), (64.5, 6), (67.5, 6), (67.7, 2), (DUR, 2)]
music *= 10 ** (env_pts(SECT) / 20)

# ================= SOUND EFFECTS =================
fx = Bus()
# terminal: PA chime, distant jet taxiing outside the glass
fx.add(chime(hz('E5'), hz('C5')), 0.9, 0.07, pan=0.3)
fx.add(jet(4.9, [(0, 0), (0.8, 0.5), (4.9, 0.6)], [(0, 2400), (4.9, 2500)], 900), 0.0, 0.05, pan=-0.3)
# takeoff: spool up, roll, rotate, climb past
tk = jet(3.9, [(0, 0.25), (0.6, 0.55), (2.0, 0.8), (3.3, 1.0), (3.9, 0.9)], [(0, 2600), (1.2, 3300), (3.9, 3600)], 2600)
fx.add(tk, 4.85, 0.13, pan=0.05)
fx.add(filt(nz(int(1.6 * SR)), 25, 120) * env_pts([(0, 0), (0.3, 1), (1.6, 0)], int(1.6 * SR)), 5.0, 0.09)    # runway rumble
# cabin: engine hum, seatbelt chime, steward's soft steps
fx.add(chime(hz('A5')), 9.2, 0.05, pan=-0.2)
for x in [12.3, 12.85, 13.4, 13.95, 14.5]: fx.add(filt(nz(int(0.08 * SR)), 80, 600) * np.exp(-tt(int(0.08 * SR)) * 40), x, 0.05, pan=0.2)
# cruise: the jet passes the camera
fx.add(jet(3.4, [(0, 0.0), (0.4, 0.6), (2.2, 1.0), (3.4, 0.7)], [(0, 3000), (3.4, 2700)], 1500), 15.1, 0.13, pan=0.2)
# radar: sweep beeps, then the return is gone
for x in np.arange(18.6, 21.6, 0.75): fx.add(beep(1150, 0.06), x, 0.04, pan=-0.1)
fx.add(beep(880, 0.25), 19.3, 0.06)
# control room: keyboard taps, radio push-to-talk with static, nothing comes back
for x in np.arange(21.7, 28.4, 0.23):
    if rng.random() < 0.55: fx.add(click(0.6, 0.012, 2000, 8000), x + rng.uniform(0, 0.08), 0.035, pan=rng.uniform(-0.6, 0.6))
for a, b in [(21.9, 23.6), (28.75, 29.95)]:
    fx.add(click(1.0, 0.015, 800, 5000), a, 0.12, pan=0.2); fx.add(squelch(0.2), a + 0.02, 0.05, pan=0.2)
    fx.add(hiss(b - a), a + 0.05, 0.03, pan=0.2)
    fx.add(click(1.0, 0.015, 800, 5000), b, 0.12, pan=0.2); fx.add(squelch(0.35), b + 0.02, 0.06, pan=0.2)
fx.add(hiss(1.0), 30.0, 0.012, pan=0.2)          # open channel: only hiss answers
# press briefing: shutters and flash whines
for x in [31.25, 31.7, 32.05, 32.5, 32.95, 33.3, 33.75, 34.05]:
    p = rng.uniform(-0.6, 0.6); fx.add(shutter(1.0), x - 0.01, 0.1, pan=p); fx.add(flash_whine(0.8, 0.4), x + 0.08, 0.02, pan=p)
# arrivals: the split-flap board
fx.add(flap(0.7, 1.0), 34.3, 0.05, pan=-0.2)
fx.add(chime(hz('G5'), hz('E5')), 35.4, 0.035, pan=0.4)
# search at sea: a patrol aircraft crosses left to right beyond the ship
fl = jet(2.9, [(0, 0.2), (1.3, 1.0), (2.9, 0.4)], [(0, 1900), (2.9, 1600)], 1200)
fl_st = np.stack([fl * np.cos((np.linspace(-0.7, 0.7, len(fl)) + 1) * np.pi / 4), fl * np.sin((np.linspace(-0.7, 0.7, len(fl)) + 1) * np.pi / 4)])
fx.add(fl_st, 37.1, 0.1)
fx.add(filt(nz(int(2.65 * SR)), 30, 90) * (0.7 + 0.3 * np.sin(2 * np.pi * 4 * tt(int(2.65 * SR)))) * seg(int(2.65 * SR), 0.2, 0.3), 37.1, 0.1)   # ship engine
# satellite pings
PINGS = [40.05, 40.4, 40.75, 41.1, 41.45, 41.95, 42.35]
for i, p in enumerate(PINGS): fx.add(ping(1760 if i < 6 else 1320, 1.0, 1.0, 0.25), p, 0.05 + 0.012 * (i == 6), pan=0.3)
# map: paper, a pin, a pen drawing the southern track
fx.add(paper(1.0, 0.4), 42.95, 0.06); fx.add(click(1.0, 0.02, 500, 4000), 43.3, 0.06)
pen_n = int(2.4 * SR); pt = tt(pen_n)
pen = filt(nz(pen_n), 2500, 7000) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * pt)) * seg(pen_n, 0.1, 0.3)
fx.add(norm(pen), 43.3, 0.018, pan=0.1)
# storm: crashes as the bow buries in the swell
for x in [46.9, 47.9, 48.6]: fx.add(filt(nz(int(1.2 * SR)), 150, 5000) * np.exp(-tt(int(1.2 * SR)) * 3) * np.minimum(1, tt(int(1.2 * SR)) / 0.08), x, 0.09, pan=rng.uniform(-0.3, 0.3))
# sonar: pings from the towfish
for x in [49.1, 50.0]: fx.add(ping(1500, 1.4, 1.0, 0.4), x, 0.06, pan=-0.2)
# beach: workers' footsteps on pebbles, gulls
def step_times(t0, t1, dist, stride):
    out = []
    for k in np.linspace(0, 1, 2000):
        s = dist * (k * k / 0.3 if k < 0.15 else 1 - (1 - k) ** 2 / 0.3 if k > 0.85 else (k - 0.075) / 0.85)
        out.append((t0 + k * (t1 - t0), s))
    res, nxt = [], stride * 0.5
    for tm, s in out:
        if s >= nxt: res.append(tm); nxt += stride
    return res
for x in step_times(50.7, 53.0, np.hypot(5.4, 0.8), 0.62 / 0.75): fx.add(crunch(rng.uniform(0.7, 1)), x, 0.06, pan=0.25)
for x in step_times(51.0, 53.6, np.hypot(6.2, 0.7), 0.62 / 0.75): fx.add(crunch(rng.uniform(0.6, 0.9)), x, 0.045, pan=0.4)
fx.add(gull(1.0, 0.5), 51.2, 0.035, pan=-0.5); fx.add(gull(0.8, 0.4), 51.75, 0.025, pan=-0.4); fx.add(gull(0.9, 0.45), 55.6, 0.025, pan=0.5)
# deep: bubbles, then a single sonar ping on the seabed
fx.add(bubbles(1.2, 1.0, 18), 56.6, 0.05)
fx.add(ping(1200, 2.0, 1.0, 0.45), 58.1, 0.05)
# memorial: a candle flicker of room tone (in ambience) and a soft distant chime
fx.add(chime(hz('C5'), hz('A4')), 60.2, 0.018, pan=-0.5)
# overlay: clock and counter ticks, info cards, headers, title and end card
EV = json.load(open('events.json'))
for kind, at in EV:
    if kind == 'tick': fx.add(click(0.9, 0.008, 2500, 9000), at, 0.04, pan=-0.05)
    elif kind == 'tickSoft': fx.add(click(0.7, 0.008, 2500, 9000), at, 0.022, pan=-0.35)
    elif kind == 'paper': fx.add(paper(1.0, 0.32), at - 0.05, 0.06, pan=0.2)
    elif kind == 'hdr': fx.add(whoosh(0.35), at - 0.18, 0.025)
    elif kind == 'title': fx.add(paper(0.8, 0.4), at - 0.1, 0.04)
    elif kind == 'card': fx.add(paper(0.6, 0.18), at, 0.006)
fx.y = reverb(fx.y, 1.2, 0.12, seed=7)

# ================= AMBIENCE (per scene, crossfaded) =================
amb = np.zeros((2, N)); t_all = tt(N)
def bed(x_st, pts, gain):
    e = env_pts(pts); amb[:] += x_st * e * gain
F = 0.25
room = np.stack([norm(filt(nz(N), 40, 400)), norm(filt(nz(N), 40, 400))])
hall = np.stack([murmur(DUR, 1.0, 1, 7), murmur(DUR, 1.0, 2, 7)])
bed(hall, [(0, 0.0), (0.3, 1), (4.9, 1), (4.9 + F, 0), (34.25 - F, 0), (34.25, 0.9), (37.1, 0.9), (37.1 + F, 0), (59.35 - F, 0), (59.35, 0.35), (64.35, 0.35), (64.35 + F, 0)], 0.03)
bed(room, [(0, 0.5), (4.9, 0.5), (4.9 + F, 0), (21.6 - F, 0), (21.6, 1), (34.25, 1), (34.25 + F, 0), (42.9 - F, 0), (42.9, 0.8), (46.65, 0.8), (46.65 + F, 0), (59.35 - F, 0), (59.35, 0.7), (64.35, 0.7), (64.35 + F, 0)], 0.03)
cab = np.stack([norm(filt(nz(N), 50, 700) + 0.02 * np.sin(2 * np.pi * 118 * t_all)), norm(filt(nz(N), 50, 700))])
bed(cab, [(8.55 - F, 0), (8.55, 1), (15.15, 1), (15.15 + F, 0)], 0.06)
wind = np.stack([norm(filt(nz(N), 200, 2500)), norm(filt(nz(N), 200, 2500))]) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.3 * t_all))
bed(wind, [(15.15 - F, 0), (15.15, 1), (18.45, 1), (18.45 + F, 0), (46.65 - F, 0), (46.65, 1.6), (48.9, 1.6), (48.9 + F, 0), (64.35 - F, 0), (64.35, 0.5), (DUR, 0.5)], 0.03)
hum = np.stack([norm(filt(nz(N), 60, 1500) + 0.4 * np.sin(2 * np.pi * 60 * t_all)), norm(filt(nz(N), 60, 1500))])
bed(hum, [(18.45 - F, 0), (18.45, 1), (31.0, 1), (31.0 + F, 0)], 0.02)
sea = np.stack([waves(DUR, 1.0, 7.0, 11, 1800), waves(DUR, 1.0, 7.0, 12, 1800, 0.4)])
bed(sea, [(37.1 - F, 0), (37.1, 1), (39.75, 1), (39.75 + F, 0), (46.65 - F, 0), (46.65, 1.8), (48.9, 1.8), (48.9 + F, 0)], 0.05)
space = np.stack([norm(filt(nz(N), 30, 200)), norm(filt(nz(N), 30, 200))])
bed(space, [(39.75 - F, 0), (39.75, 1), (42.9, 1), (42.9 + F, 0)], 0.035)
under = np.stack([norm(filt(nz(N), 20, 300)), norm(filt(nz(N), 20, 300))])
bed(under, [(48.9 - F, 0), (48.9, 1), (50.7, 1), (50.7 + F, 0), (56.6 - F, 0), (56.6, 1.1), (59.35, 1.1), (59.35 + F, 0)], 0.07)
surf = np.stack([waves(DUR, 1.0, 6.25, 21, 3000, 0.0), waves(DUR, 1.0, 6.25, 22, 3000, 0.1)]) + 0.5 * np.stack([pebbles(DUR, 1.0, 120, 3), pebbles(DUR, 1.0, 120, 4)])
bed(surf, [(50.7 - F, 0), (50.7, 1), (53.9, 1), (54.2, 0.7), (56.6, 0.7), (56.6 + F, 0), (64.35 - F, 0), (64.35, 0.55), (69.9, 0.4), (DUR, 0)], 0.045)
crackle = np.zeros(N)
for x in np.arange(59.4, 64.3, 0.05):
    if rng.random() < 0.25: c = click(rng.uniform(0.2, 1), 0.004, 2000, 9000); i = int(x * SR); crackle[i:i + len(c)] += c
amb += np.stack([crackle, crackle]) * 0.008

# ================= MIX =================
voice = load('narration.mp3')[:N]; voice = np.pad(voice, (0, N - len(voice)))
hop = 441; fr = N // hop; rms = np.sqrt((voice[:fr * hop].reshape(fr, hop) ** 2).mean(1))
act = np.clip((20 * np.log10(rms + 1e-6) + 42) / 14, 0, 1); env = np.zeros(fr); y = 0
for i, a in enumerate(act): y += (0.5 if a > y else 0.035) * (a - y); env[i] = y
duckv = np.interp(np.arange(N), np.arange(fr) * hop, env)
def level(x):
    m = x if x.ndim == 1 else x.mean(0); a = np.abs(m); return 20 * np.log10(np.sqrt((m[a > 1e-4] ** 2).mean()) + 1e-9)
v_db = level(voice); m_db = level(music)
music_g = 10 ** ((v_db - 14 - m_db) / 20)        # music ~14 dB under the voice in the gaps, ~18 dB under while he speaks
mix = np.stack([voice, voice]) * 0.95 + music * music_g * (1 - 0.38 * duckv) + fx.y * (1 - 0.2 * duckv) + amb * (1 - 0.25 * duckv)
fo = int(0.45 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
sc = 0.89 / pk
np.savez('stems.npz', music=(music * music_g * (1 - 0.38 * duckv) * sc).astype(np.float32), fx=(fx.y * sc).astype(np.float32), amb=(amb * sc).astype(np.float32), voice=(voice * 0.95 * sc).astype(np.float32))
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')

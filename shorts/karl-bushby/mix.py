# The 28-Year Walk Home (Karl Bushby) short: original score + sound design + ambience, mixed under the narration.
# Everything is synthesized from scratch with numpy (no samples, no third-party music). Output: mix_raw.wav
import numpy as np, json, subprocess

SR = 44100
DUR = 71.0
N = int(DUR * SR)
rng = np.random.default_rng(1998)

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

# ---------------- shared SFX (same as the castle short) ----------------
def squeak(vel=1.0, dur=0.22, f=1250):  # wheelbarrow wheel squeak
    n = int(dur * SR); t = tt(n); fr = f * (1 + 0.25 * np.sin(np.pi * t / dur))
    ph = np.cumsum(fr) / SR; x = np.sin(2 * np.pi * ph) + 0.4 * np.sin(4 * np.pi * ph)
    return vel * norm(filt(x, 600, 4000, 2)) * np.sin(np.pi * t / dur) ** 2
def footstep(vel=1.0, soft=True):
    n = int(0.12 * SR); t = tt(n)
    x = filt(nz(n), 100, 1400 if soft else 3000) * np.exp(-t * 45) + 0.5 * np.sin(2 * np.pi * 80 * t) * np.exp(-t * 60)
    return vel * norm(x) * np.minimum(1, t / 0.002)
def crackle(dur, vel=1.0, rate=22, seed=12):  # wood fire
    r = np.random.default_rng(seed); n = int(dur * SR); x = 0.35 * filt(r.standard_normal(n), 80, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.8 * tt(n)))
    for _ in range(int(rate * dur)):
        m = int(r.uniform(0.003, 0.02) * SR); i = r.integers(0, n - m); x[i:i + m] += r.uniform(0.3, 1.2) * filt(r.standard_normal(m), 1500, 9000) * np.exp(-tt(m) * 400)
    return vel * norm(x)
def lark(vel=1.0, dur=1.6, seed=1):
    r = np.random.default_rng(seed); n = int(dur * SR); x = np.zeros(n); tm = 0.0
    while tm < dur - 0.08:
        m = int(r.uniform(0.025, 0.07) * SR); u = tt(m) / (m / SR); f0 = r.uniform(2600, 5200); f1 = f0 * r.uniform(0.7, 1.4)
        ph = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * u) / SR; i = int(tm * SR)
        if i + m < n: x[i:i + m] += np.sin(ph) * np.sin(np.pi * u) * r.uniform(0.4, 1)
        tm += m / SR + r.uniform(0.01, 0.06)
    return vel * norm(x)
def crickets(dur, vel=1.0, seed=2, f=4400):
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for k in range(3):
        fk = f * r.uniform(0.92, 1.08); rate = r.uniform(14, 18); burst = r.uniform(0.25, 0.5)
        gate = (np.sin(2 * np.pi * rate * t + r.uniform(0, 6)) > 0.3) * (((t * r.uniform(1.4, 2.1) + r.uniform(0, 1)) % 1) < burst)
        x += np.sin(2 * np.pi * fk * t) * filt(gate.astype(float), None, 300, 2)
    return vel * norm(x)
def seal_press(vel=1.0):  # wax seal: a soft squash and a dull knock
    n = int(0.4 * SR); t = tt(n)
    x = 0.8 * np.sin(2 * np.pi * np.cumsum(140 * (1 + 0.8 * np.exp(-t * 30))) / SR) * np.exp(-t * 20) + 0.5 * filt(nz(n), 300, 2500) * np.exp(-t * 25)
    return vel * norm(x)
def rustle(dur, vel=1.0, rate=90, lo=2500, hi=10000, seed=6):  # light paper / dry grass rustle
    r = np.random.default_rng(seed); n = int(dur * SR); x = 0.25 * filt(r.standard_normal(n), lo, hi)
    g = int(0.01 * SR)
    for _ in range(int(rate * dur)):
        i = r.integers(0, n - g); x[i:i + g] += r.uniform(0.2, 1) * filt(r.standard_normal(g), lo, hi) * np.exp(-tt(g) * 400)
    return vel * norm(x)
def step_times(t0, t1, dist, stride):
    res, nxt = [], stride * 0.5
    for k in np.linspace(0, 1, 2000):
        s = dist * (k * k / 0.3 if k < 0.15 else 1 - (1 - k) ** 2 / 0.3 if k > 0.85 else (k - 0.075) / 0.85)
        if s >= nxt: res.append(t0 + k * (t1 - t0)); nxt += stride
    return res
# ---------------- instruments ----------------
def brass(notes, dur, vel=1.0, att=0.06, rel=0.3, bright=2600, vib=0.003):  # brass section: saws that open up on the attack
    n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for nm in notes:
        f = hz(nm) if isinstance(nm, str) else nm
        for det in (-0.003, 0.0, 0.0035):
            v = 1 + vib * np.sin(2 * np.pi * (5.0 + det * 300) * t + rng.uniform(0, 6)) * np.clip((t - 0.2) / 0.3, 0, 1)
            ph = np.cumsum(f * (1 + det) * v) / SR; x += 2 * (ph % 1) - 1
    dark = filt(x, 50, bright * 0.3, 2); brt = filt(x, 50, bright, 2)
    b = np.minimum(1, t / att) * (0.5 + 0.5 * np.exp(-t / 0.3))
    e = np.minimum(1, t / att) * np.minimum(1, np.maximum(0, (dur - t) / rel))
    return vel * norm(dark + (brt - dark) * b) * e
def horn(f, dur, vel=1.0): return brass([f], dur, vel, 0.12, min(0.5, dur * 0.4), 1500, 0.004)
def celesta(f, dur=2.2, vel=1.0):
    n = int(dur * SR); t = tt(n)
    x = sum(a * np.sin(2 * np.pi * f * m * t + rng.uniform(0, 6)) * np.exp(-t * d) for m, a, d in [(1, 1, 2.2), (2.0, 0.35, 4.5), (3.0, 0.08, 7), (4.0, 0.12, 9)])
    x += 0.15 * filt(nz(n), 2000, 9000) * np.exp(-t * 200)
    return vel * norm(x) * np.minimum(1, t / 0.0015)
def harp(f, dur=1.6, vel=1.0):
    x = pluck(f, dur, 0.35, 0.997); n = len(x); t = tt(n); x = x + 0.4 * np.sin(2 * np.pi * f * t) * np.exp(-t * 2.5)
    return vel * norm(filt(x, 60, 5000, 2)) * seg(n, 0.001, 0.2)
def pizz(f, vel=1.0, dur=0.55):
    x = pluck(f, dur, 0.28, 0.986); n = len(x); t = tt(n); x = x + 0.25 * np.sin(2 * np.pi * f * t) * np.exp(-t * 9)
    return vel * norm(filt(x, 60, 3500, 2)) * seg(n, 0.001, 0.12)
def glock(f, dur=1.2, vel=1.0):
    n = int(dur * SR); t = tt(n); x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for m, a, d in [(1, 1, 3), (2.76, 0.4, 7), (5.4, 0.2, 12)])
    return vel * norm(x) * np.minimum(1, t / 0.001)
def cymbal(vel=1.0, dur=2.6):
    n = int(dur * SR); t = tt(n); x = filt(nz(n), 2500, 14000) * np.exp(-t * 1.6)
    x += 0.25 * sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * 2.5) for f in (3120, 4470, 5530, 7210))
    return vel * norm(x) * np.minimum(1, t / 0.002)
def swell_cym(dur=1.6, vel=1.0):  # a soft mallet roll on a suspended cymbal, rising
    n = int(dur * SR); t = tt(n); return vel * norm(filt(nz(n), 3000, 12000)) * (t / dur) ** 2.2 * seg(n, 0.01, 0.05)
def troll(f, dur, v0=0.2, v1=1.0, rate=18):  # timpani roll
    x = np.zeros(int((dur + 1.0) * SR))
    for k, at in enumerate(np.arange(0, dur, 1 / rate)):
        s = timp(f, 1.0, 0.6) * (v0 + (v1 - v0) * at / dur) * (0.8 + 0.2 * (k % 2)); i = int(at * SR); x[i:i + len(s)] += s
    return x
def woodblock(vel=1.0, f=900):
    n = int(0.12 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 45) + 0.3 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 70))
def brushes(vel=1.0, dur=0.18):
    n = int(dur * SR); t = tt(n); return vel * norm(filt(nz(n), 2500, 9000)) * np.exp(-t * 18) * np.minimum(1, t / 0.004)

# ================= THE 28-YEAR WALK HOME: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is an original piece in D major (84 bpm): a gentle piano motif that becomes the journey theme, darkens for the
# storm and the closed borders, builds through the Caspian and the decades, and opens out at the homecoming.
# The sound effects are timed from the same numbers the picture uses (walking speeds, the truck's braking curve, the
# swimmers' stroke rate, the door, the crowd), and from the overlay's own event list (events.json).
STRIDE = lambda k: 2 * 0.74 * np.sin(0.48 * k)
BEAT = 60 / 84

# ---------------- extra SFX ----------------
def tick(vel=1.0):
    n = int(0.03 * SR); t = tt(n); x = np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 260) + 0.4 * filt(nz(n), 3000, 9000) * np.exp(-t * 400)
    return vel * norm(x)
def stamp(vel=1.0):  # a red cross stamped on: a punchy low thud and a slap
    n = int(0.5 * SR); t = tt(n)
    x = np.sin(2 * np.pi * np.cumsum(70 + 90 * np.exp(-t * 40)) / SR) * np.exp(-t * 14) + 0.6 * filt(nz(n), 400, 5000) * np.exp(-t * 60)
    return vel * norm(x) * np.minimum(1, t / 0.002)
def pop(vel=1.0, f=880):
    n = int(0.25 * SR); t = tt(n); x = np.sin(2 * np.pi * f * (1 + 0.5 * np.exp(-t * 60)) * t) * np.exp(-t * 18)
    return vel * norm(x) * np.minimum(1, t / 0.002)
def shimmer(dur, vel=1.0, seed=4):  # glittering rising sparkle (the route drawing itself across the globe)
    r = np.random.default_rng(seed); n = int(dur * SR); x = np.zeros(n)
    for k in range(int(dur * 26)):
        at = r.uniform(0, dur - 0.3); f = 1400 * 2 ** (1.6 * at / dur + r.uniform(0, 0.6)); b = glock(f, 0.5, r.uniform(0.3, 1)); i = int(at * SR); x[i:i + len(b)] += b[:n - i]
    return vel * norm(filt(x, 900, 12000)) * np.minimum(1, tt(n) / dur * 1.5)
def rain(dur, vel=1.0, seed=21):
    r = np.random.default_rng(seed); n = int(dur * SR); x = 0.6 * norm(filt(r.standard_normal(n), 400, 9000))
    g = int(0.004 * SR)
    for _ in range(int(dur * 900)):
        i = r.integers(0, n - g); x[i:i + g] += r.uniform(0.1, 0.7) * r.standard_normal(g) * np.exp(-tt(g) * 1500)
    return vel * norm(filt(x, 250, 11000))
def thunder(vel=1.0, dur=5.0, seed=8):
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    crack = filt(r.standard_normal(n), 500, 8000) * np.exp(-t * 9) * (1 + 0.8 * (r.random(n) > 0.995))
    roll = filt(r.standard_normal(n), 25, 260) * np.exp(-t * 0.9) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 1.3 * t + 1)))
    return vel * norm(0.7 * norm(crack) + norm(roll)) * np.minimum(1, t / 0.004)
def insects(dur, vel=1.0, seed=31):  # tropical forest: pulsing insect chorus and a few birds
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for k in range(4):
        f = r.uniform(3800, 7200); rate = r.uniform(18, 40)
        x += np.sin(2 * np.pi * f * t) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * rate * t + r.uniform(0, 6)))) * (0.6 + 0.4 * np.sin(2 * np.pi * r.uniform(0.2, 0.6) * t))
    x = filt(x, 2500, 9000) * 0.5
    for k in range(int(dur * 1.6)):
        at = r.uniform(0, dur - 0.5); m = int(r.uniform(0.25, 0.45) * SR); u = tt(m) / (m / SR); f0 = r.uniform(1400, 2600)
        fr = f0 * (1 + 0.35 * np.sin(2 * np.pi * r.uniform(5, 9) * u * (m / SR))) * (1 + r.choice([-0.3, 0.3]) * u)
        i = int(at * SR); x[i:i + m] += 0.8 * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * u)
    return vel * norm(x)
def cicadas(dur, vel=1.0, seed=33):
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    x = filt(r.standard_normal(n), 4200, 7500, 2) * (0.55 + 0.45 * np.sin(2 * np.pi * 52 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * t + 1))
    return vel * norm(x)
def snowstep(vel=1.0):  # crunch on hard snow
    n = int(0.16 * SR); t = tt(n); x = filt(nz(n), 700, 6000) * np.exp(-t * 22)
    for _ in range(14):
        i = rng.integers(0, n // 2); m = int(0.003 * SR); x[i:i + m] += rng.uniform(0.4, 1.2) * filt(nz(m), 2000, 9000)
    return vel * norm(x) * np.minimum(1, t / 0.004)
def leafstep(vel=1.0):
    n = int(0.15 * SR); t = tt(n); x = 0.6 * filt(nz(n), 1500, 9000) * np.exp(-t * 25) + 0.5 * filt(nz(n), 80, 500) * np.exp(-t * 50)
    return vel * norm(x)
def scrape(dur, vel=1.0, seed=41):  # a sled sliding over snow
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    x = filt(r.standard_normal(n), 300, 2500) * (0.7 + 0.3 * np.sin(2 * np.pi * 1.8 * t + 1)) + 0.3 * filt(r.standard_normal(n), 2500, 7000)
    return vel * norm(x) * seg(n, 0.2, 0.3)
def rolling(dur, vel=1.0, seed=43, rate=1.4):  # the cart's two wheels on a road: low rumble, rattle, now and then a squeak
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    x = norm(filt(r.standard_normal(n), 40, 400)) * (0.8 + 0.2 * np.sin(2 * np.pi * rate * t)) + 0.25 * norm(filt(r.standard_normal(n), 1500, 6000)) * (r.random(n) > 0.4)
    for at in np.arange(r.uniform(0.3, 0.9), dur - 0.3, r.uniform(1.6, 2.4)): s = squeak(0.35, 0.18, r.uniform(1100, 1400)); i = int(at * SR); x[i:i + len(s)] += s[:n - i]
    return vel * norm(x) * seg(n, 0.15, 0.2)
def splash(vel=1.0, big=False):
    n = int((0.45 if big else 0.28) * SR); t = tt(n)
    x = filt(nz(n), 500, 9000) * np.exp(-t * (10 if big else 16)) * (1 + 0.6 * np.sin(2 * np.pi * 31 * t)) + 0.4 * filt(nz(n), 80, 600) * np.exp(-t * 25)
    b = bubbles(n / SR, 0.25, 30); x[:len(b)] += b
    return vel * norm(x) * np.minimum(1, t / 0.006)
def engine(rpm_pts, dur, vel=1.0, cyl=4, lp=1800):  # a petrol engine: firing harmonics over a noise bed
    n = int(dur * SR); t = tt(n); rpm = np.interp(t, *zip(*rpm_pts)); f = rpm / 60 * cyl / 2
    ph = np.cumsum(f) / SR * 2 * np.pi; x = sum(a * np.sin(k * ph + rng.uniform(0, 6)) for k, a in [(1, 1), (2, 0.6), (3, 0.35), (4, 0.2), (6, 0.1)])
    x = x * (0.7 + 0.3 * np.sin(ph / 2)) + 0.6 * filt(nz(n), 80, 900)
    return vel * norm(filt(x, 30, lp, 2))
def squeal(dur, vel=1.0):  # brakes
    n = int(dur * SR); t = tt(n); f = 2900 + 120 * np.sin(2 * np.pi * 7 * t) + 300 * t / dur
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(np.pi * t / dur)) + 0.4 * filt(nz(n), 600, 3000)
    return vel * norm(x) * seg(n, 0.15, 0.25)
def tyres(dur, vel=1.0):  # rolling tyres on asphalt
    n = int(dur * SR); return vel * norm(filt(nz(n), 150, 1500)) * seg(n, 0.1, 0.2)
def latch(vel=1.0):
    a = click(1.0, 0.02, 800, 5000); b = click(0.7, 0.03, 300, 2500); x = np.zeros(int(0.15 * SR)); x[:len(a)] += a; x[int(0.06 * SR):int(0.06 * SR) + len(b)] += b
    return vel * x
def creak(dur=0.7, vel=1.0):  # door hinge
    n = int(dur * SR); t = tt(n); f = 380 + 240 * np.sin(np.pi * t / dur) + 30 * np.sin(2 * np.pi * 11 * t)
    pulse = (np.sin(2 * np.pi * np.cumsum(f) / SR) > 0.85).astype(float)
    return vel * norm(filt(pulse, 300, 3500, 2)) * np.sin(np.pi * t / dur) ** 0.8
def claps(dur, vel=1.0, rate=40, seed=51):  # applause
    r = np.random.default_rng(seed); n = int(dur * SR); x = np.zeros(n); g = int(0.012 * SR)
    for _ in range(int(rate * dur)):
        i = r.integers(0, n - g); x[i:i + g] += r.uniform(0.3, 1) * filt(r.standard_normal(g), r.uniform(800, 1500), 7000) * np.exp(-tt(g) * 500)
    return vel * norm(x)
def cheer(dur, vel=1.0, seed=52):  # crowd cheering: voices up an octave and brighter, a couple of whistles
    r = np.random.default_rng(seed); x = murmur(dur, 1.0, seed, 14); n = len(x); t = tt(n)
    x = filt(x, 300, 4500) * 0.8
    for k in range(3):
        at = r.uniform(0.1, max(0.2, dur - 0.8)); m = int(0.5 * SR); u = tt(m) / 0.5; f = r.uniform(1800, 2400) * (1 + 0.25 * np.sin(np.pi * u))
        i = int(at * SR)
        if i + m < n: x[i:i + m] += 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u) ** 2
    return vel * norm(x)
def snap(vel=1.0):  # goggle strap
    n = int(0.08 * SR); t = tt(n); return vel * norm(filt(nz(n), 600, 4000) * np.exp(-t * 80) + 0.6 * np.sin(2 * np.pi * 300 * t) * np.exp(-t * 60))
def putter(dur, vel=1.0):  # a support boat idling
    n = int(dur * SR); t = tt(n); ph = 2 * np.pi * 11 * t
    x = (np.sin(ph) > 0.6).astype(float); x = filt(x, 30, 500, 2) + 0.4 * filt(nz(n), 40, 300)
    return vel * norm(x)
def steps(t0, t1, speed, stride, phase=0.5):
    out, k = [], 0
    while True:
        at = t0 + (k + phase) * stride / speed
        if at >= t1: return out
        out.append(at); k += 1

# ================= MUSIC =================
music = np.zeros((2, N))
def put(x, at, gain=1.0, pan=0.0):
    i = int(round(at * SR)); st = pan_st(x, pan) if x.ndim == 1 else x
    if i < 0: st = st[:, -i:]; i = 0
    L = min(st.shape[1], N - i)
    if L > 0: music[:, i:i + L] += gain * st[:, :L]
CH = {'D': ['D3', 'A3', 'D4', 'F#4'], 'A': ['A2', 'E3', 'A3', 'C#4'], 'Bm': ['B2', 'F#3', 'B3', 'D4'], 'G': ['G2', 'D3', 'G3', 'B3'],
      'D/F#': ['F#2', 'A3', 'D4', 'F#4'], 'Em': ['E3', 'B3', 'E4', 'G4'], 'F#': ['F#2', 'C#3', 'A#3', 'C#4'], 'F#sus': ['F#2', 'C#3', 'B3', 'C#4'],
      'Asus': ['A2', 'E3', 'A3', 'D4'], 'Dadd9': ['D3', 'A3', 'E4', 'F#4'], 'Gmaj7': ['G2', 'D3', 'F#3', 'B3']}
ROOT = {k: v[0] for k, v in CH.items()}
def up(n, o=1): return n[:-1] + str(int(n[-1]) + o)
def chords(seq, t0, L, vel=0.5, kind='strings', bright=1500, att=0.5):
    for k, c in enumerate(seq):
        at = t0 + k * L
        if kind == 'strings': put(strings(CH[c], L + 0.6, vel, att, 0.8, bright), at, 1.0)
        else: put(pad(CH[c], L + 0.8, vel, att, 1.0), at, 1.0)
        put(strings([up(ROOT[c], -1)], L + 0.6, vel * 0.55, att, 0.8, 500), at, 1.0)     # basses
def arps(seq, t0, L, vel=0.22, inst='pizz', step=BEAT / 2, pattern=(0, 2, 1, 3, 2, 1, 3, 2)):
    for k, c in enumerate(seq):
        notes = [up(n) for n in CH[c]]; m = int(round(L / step))
        for j in range(m):
            at = t0 + k * L + j * step; f = hz(notes[pattern[j % len(pattern)] % len(notes)])
            s = pizz(f, vel) if inst == 'pizz' else harp(f, 1.2, vel) if inst == 'harp' else piano(f, 1.6, vel)
            put(s, at, 1.0, pan=0.25 * np.sin(j * 1.7))
def melody(notes, t0, vel=0.32, inst='piano'):   # [(beat offset, note, beats), ...]
    for b, nm, d in notes:
        f = hz(nm)
        s = piano(f, max(1.2, d * BEAT + 0.8), vel) if inst == 'piano' else horn(f, d * BEAT + 0.3, vel) if inst == 'horn' else celesta(f, 1.8, vel) if inst == 'celesta' else strings([nm], d * BEAT + 0.4, vel, 0.15, 0.4, 2600)
        put(s, t0 + b * BEAT, 1.0, pan=-0.1)
L2 = 2 * BEAT; L4 = 4 * BEAT
THEME = [(0, 'F#5', 1.5), (1.5, 'E5', 0.5), (2, 'D5', 2), (4, 'E5', 1.5), (5.5, 'F#5', 0.5), (6, 'A5', 2), (8, 'B5', 1.5), (9.5, 'A5', 0.5), (10, 'F#5', 2), (12, 'E5', 3)]
# 1. hook (0 - 5.55): a quiet piano motif over a soft pad
for k, c in enumerate(['D', 'A', 'Bm', 'G']):
    put(pad(CH[c], L2 + 1.0, 0.3, 0.6, 0.9), 0.35 + k * L2, 0.6)
    for j, nn in enumerate([0, 2, 3, 2]): put(piano(hz(up(CH[c][1 + (nn % 3)])), 1.8, 0.28), 0.35 + k * L2 + j * BEAT / 2, 1.0, pan=0.2)
# 2. the world (5.55 - 12.4): pizzicato pulse enters; a swell as the route draws itself
chords(['D', 'A', 'Bm', 'G', 'D/F#'], 5.55, L2, 0.32, 'pad', att=0.6)
arps(['D', 'A', 'Bm', 'G', 'D/F#'], 5.55, L2, 0.18)
put(swell_cym(3.2, 0.25), 9.2, 1.0); put(timp(hz('D2'), 0.5), 12.4, 1.0)
# 3-4. Punta Arenas and the rule (12.4 - 23.85): the journey theme
seq = ['D', 'A', 'Bm', 'G', 'D', 'A', 'G', 'A']
chords(seq, 12.4, L2, 0.36, 'strings', 1400, 0.4); arps(seq, 12.4, L2, 0.2)
melody(THEME, 12.4 + L4, 0.3, 'piano')
for j in range(int((23.85 - 12.4) / BEAT)):
    at = 12.4 + j * BEAT; put(tom(0.22, 62, 0.4), at, 1.0) if j % 2 == 0 else put(brushes(0.12), at, 1.0, pan=0.3)
# 5. the storm (23.85 - 27.45): minor, low strings and a timpani roll into the lightning
chords(['Bm', 'G', 'Em', 'F#sus'], 23.85, (27.45 - 23.85) / 4, 0.42, 'strings', 900, 0.3)
put(troll(hz('F#2'), 2.25, 0.15, 0.9), 23.9, 0.35); put(boom(3.5, 0.6), 26.15, 1.0); put(brass(['F#2', 'C#3', 'F#3'], 1.2, 0.35, 0.03, 0.8, 1400), 26.15, 1.0)
# 6-7. jungle and desert (27.45 - 30.55): driving toms
chords(['G', 'A', 'Bm', 'Asus'], 27.45, (30.55 - 27.45) / 4, 0.36, 'strings', 1600, 0.2); arps(['G', 'A', 'Bm', 'Asus'], 27.45, (30.55 - 27.45) / 4, 0.2)
for j in range(int((30.55 - 27.45) / (BEAT / 2))): put(tom(0.25 if j % 2 == 0 else 0.13, 88 if j % 4 else 70, 0.35), 27.45 + j * BEAT / 2, 1.0, pan=0.3 * (-1) ** j)
# 8. the Bering Strait (30.55 - 34.3): high, icy strings and celesta
chords(['Dadd9', 'Gmaj7'], 30.55, (34.3 - 30.55) / 2, 0.3, 'strings', 3200, 0.6)
melody([(0, 'A5', 1), (1, 'E6', 1), (2, 'F#6', 2), (4, 'D6', 1), (5, 'A5', 1), (6, 'B5', 2)], 30.75, 0.22, 'celesta')
# 9. blocked (34.3 - 36.4): the music falls away to a low drone
put(pad(['D2', 'A2', 'D3'], 2.5, 0.45, 0.2, 0.8), 34.3, 0.7); put(strings(['C3', 'C#3'], 2.2, 0.18, 0.4, 0.6, 700), 34.35, 1.0)
# 10. the shore (36.4 - 38.65): rebuilding, a riser and a timpani roll into the open sea
put(riser(2.25, 0.3, 300, 5000), 36.4, 1.0); put(troll(hz('A2'), 2.1, 0.1, 0.8), 36.5, 0.3); put(strings(CH['Asus'], 2.4, 0.3, 1.5, 0.3, 1500), 36.4, 1.0)
# 11. the Caspian (38.65 - 43.25): the theme, full strings and horn
seq = ['D', 'A', 'Bm', 'G']
chords(seq, 38.65, (43.25 - 38.65) / 4, 0.42, 'strings', 1800, 0.3); arps(seq, 38.65, (43.25 - 38.65) / 4, 0.18, 'harp')
melody([(b * 0.8, nm, d * 0.8) for b, nm, d in THEME[:8]], 38.65, 0.26, 'horn'); put(cymbal(0.3, 3), 38.65, 1.0)
# 12. the decades (43.25 - 47.85): a clock-like pulse, the chord moving on at each wipe, then a breath at the cliff
W = [43.25, 44.05, 44.85, 45.65, 46.45]
for k, c in enumerate(['Bm', 'G', 'D', 'A', 'Asus']):
    L = (W[k + 1] if k + 1 < len(W) else 47.0) - W[k]; put(strings(CH[c], L + 0.5, 0.36 + 0.03 * k, 0.15, 0.4, 1600 + 300 * k), W[k], 1.0)
    put(strings([up(ROOT[c], -1)], L + 0.5, 0.2, 0.15, 0.4, 500), W[k], 1.0)
for j in range(int((46.9 - 43.25) / (BEAT / 2))): put(woodblock(0.18 if j % 2 else 0.28, 1100 if j % 2 else 850), 43.25 + j * BEAT / 2, 1.0, pan=0.35 * (-1) ** j)
put(strings(['A3', 'D4', 'E4', 'A4'], 1.6, 0.26, 0.4, 0.8, 2400), 46.95, 1.0)
# 13. the Channel (47.85 - 50.55): a hush, then the swell towards home
put(strings(['D4', 'A4', 'E5'], 2.9, 0.26, 0.8, 0.6, 2600), 47.85, 1.0); put(pad(['D2', 'A2'], 2.9, 0.3, 0.8, 0.6), 47.85, 0.8)
for b, nm in [(0.5, 'F#5'), (1.5, 'E5'), (2.5, 'D5')]: put(piano(hz(nm), 2.0, 0.24), 47.85 + b * BEAT, 1.0)
put(swell_cym(1.5, 0.28), 49.05, 1.0); put(troll(hz('A2'), 1.3, 0.1, 0.6), 49.25, 0.25)
# 14. home (50.55 - 56.0): pared back as he walks up the street (solo piano over soft strings); a suspended chord swells like
# a held breath while the door opens and she comes out; the music breathes out just before the hug; then the strings sing the
# theme's opening phrase over a warm G - D/F# - A - D as they hold each other, resolving home on D as the shot ends.
put(strings(['D3', 'A3', 'F#4'], 1.9, 0.2, 0.7, 0.6, 1400), 50.55, 1.0); put(pad(['D2', 'A2'], 1.9, 0.22, 0.7, 0.6), 50.55, 0.7)
for b, nm in [(0, 'F#5'), (1.5, 'E5'), (2, 'D5')]: put(piano(hz(nm), 2.4, 0.26), 50.65 + b * BEAT, 1.0, pan=-0.1)
put(strings(CH['Asus'], 1.95, 0.36, 1.5, 0.35, 1900), 52.0, 1.0); put(strings(['A1'], 1.95, 0.2, 1.2, 0.35, 450), 52.0, 1.0)
put(strings(['E5'], 1.85, 0.16, 1.4, 0.3, 2800), 52.1, 1.0)
for b, nm in [(0, 'A4'), (1, 'B4'), (1.75, 'C#5')]: put(piano(hz(nm), 1.8, 0.2), 52.55 + b * BEAT, 1.0, pan=-0.15)
put(swell_cym(0.8, 0.3), 53.2, 1.0)
for k, nm in enumerate(['D5', 'E5', 'F#5', 'A5', 'B5', 'D6']): put(harp(hz(nm), 1.4, 0.13), 53.7 + k * 0.05, 1.0, pan=-0.3 + 0.12 * k)
put(timp(hz('D2'), 0.5), 54.0, 1.0)
chords(['G', 'D/F#', 'A', 'D'], 54.0, (56.6 - 54.0) / 4, 0.46, 'strings', 2400, 0.35)
put(brass(['D3', 'A3', 'D4', 'F#4'], 1.8, 0.28, 0.35, 1.0, 1900), 54.0, 1.0); melody([(0, 'A4', 2), (2, 'B4', 1), (3, 'A4', 2)], 54.0, 0.15, 'horn')
melody([(0, 'F#5', 1.5), (1.5, 'E5', 0.5), (2, 'D5', 2.4)], 54.0, 0.3, 'strings')
# 15. the numbers (56.0 - 64.7): warm and steady under the voice; a hit on '28 years'
seq = ['D', 'A', 'Bm', 'G', 'D', 'A']
chords(seq, 56.0, (62.7 - 56.0) / 6, 0.36, 'strings', 1800, 0.4); arps(seq, 56.0, (62.7 - 56.0) / 6, 0.15, 'harp')
for k, at in enumerate([59.05, 59.3, 59.55, 59.8]): put(glock(hz(['D6', 'F#6', 'A6', 'D7'][k]), 1.4, 0.22), at, 1.0, pan=[-0.4, -0.1, 0.2, 0.45][k])
put(boom(3.0, 0.55), 62.7, 1.0); put(cymbal(0.35, 3.0), 62.7, 1.0); put(timp(hz('D2'), 0.8), 62.7, 1.0)
put(brass(['D3', 'A3', 'D4', 'F#4', 'A4'], 1.8, 0.42, 0.04, 1.0, 2400), 62.7, 1.0); put(strings(CH['D'], 2.4, 0.4, 0.05, 1.2, 2400), 62.7, 1.0)
# 16. the end (64.7 - 71): the opening motif again, and a last open chord
for k, c in enumerate(['G', 'D/F#', 'Gmaj7']):
    put(pad(CH[c], L2 + 1.2, 0.3, 0.7, 1.0), 64.75 + k * L2, 0.7)
    for j, nn in enumerate([0, 2, 3, 2]): put(piano(hz(up(CH[c][1 + (nn % 3)])), 2.0, 0.24), 64.75 + k * L2 + j * BEAT / 2, 1.0, pan=0.2)
put(strings(['D3', 'A3', 'D4', 'F#4', 'A4'], 4.2, 0.32, 1.2, 2.5, 1800), 67.4, 1.0); put(piano(hz('D4'), 3.5, 0.3), 67.55, 1.0); put(piano(hz('A4'), 3.5, 0.22), 67.6, 1.0); put(piano(hz('F#5'), 3.5, 0.2), 67.65, 1.0)
music = reverb(music, 2.6, 0.3, seed=11)

# ================= SOUND EFFECTS =================
fx = Bus()
# 2. globe: the plane flies off and is crossed out; the short way is crossed out; the route draws itself; Hull's pin
fx.add(whoosh(0.5, 0.7), 5.35, 0.02); fx.add(jet(1.5, [(0, 0), (0.4, 1), (1.2, 0.7), (1.5, 0)], [(0, 500), (1.5, 420)], 3000), 5.55, 0.03, pan=-0.3)
for at in (6.05, 7.0, 34.95, 35.15): fx.add(stamp(1.0), at, 0.05)
fx.add(shimmer(2.5, 1.0), 8.95, 0.012); fx.add(pop(1.0, 1320), 11.35, 0.025); fx.add(pop(0.8, 990), 11.4, 0.012)
fx.add(shimmer(0.6, 1.0, 5), 35.75, 0.01)
# 3. Punta Arenas: he shrugs the harness on, then walks with the cart
fx.add(rustle(0.4, 1.0, 120, 800, 5000), 13.85, 0.012)
for at in steps(15.1, 18.4, 1.15, STRIDE(0.8)): fx.add(footstep(0.9, False), at, 0.022, pan=0.15)
fx.add(rolling(3.3, 1.0), 15.1, 0.02, pan=0.2)
fx.add(gull(1.0), 13.0, 0.006, pan=-0.6); fx.add(gull(0.8, 0.5), 16.4, 0.005, pan=0.5)
# 4. the pickup: comes up from behind, brakes, idles beside him, pulls away; he walks before and after
for at in steps(18.4, 21.15, 1.15, STRIDE(0.8)) + steps(23.0, 23.85, 1.1, STRIDE(0.8)): fx.add(footstep(0.85, False), at, 0.02, pan=0.15)
fx.add(rolling(2.75, 0.9, 44), 18.4, 0.016, pan=0.2); fx.add(rolling(0.9, 0.9, 45), 23.0, 0.016, pan=0.2)
fx.add(engine([(0, 2600), (1.4, 2600), (2.9, 900), (4.35, 820), (4.5, 1800), (5.45, 2600)], 5.45, 1.0) * env_pts([(0, 0.15), (1.4, 0.7), (2.9, 1.0), (4.35, 0.6), (5.45, 0.85)], int(5.45 * SR)), 18.4, 0.05, pan=-0.2)
fx.add(tyres(2.9, 1.0) * env_pts([(0, 0.3), (1.4, 1.0), (2.9, 0.1)], int(2.9 * SR)), 18.4, 0.025, pan=-0.2)
fx.add(squeal(1.1, 1.0), 20.2, 0.008, pan=-0.2); fx.add(tyres(1.1, 1.0) * np.linspace(0, 1, int(1.1 * SR)), 22.75, 0.02, pan=-0.3)
# 5. the storm: rain, his slow steps, the cart, thunder on the flash
for at in steps(23.85, 27.45, 0.75, STRIDE(0.62)): fx.add(footstep(0.7), at, 0.016, pan=0.1)
fx.add(rolling(3.6, 0.8, 46, 0.9), 23.85, 0.012); fx.add(thunder(1.0), 26.15, 0.12, pan=-0.2)
# 6. the jungle: steps on leaves
for at in steps(27.45, 29.0, 1.0, STRIDE(0.75)): fx.add(leafstep(0.8), at, 0.018, pan=-0.1)
fx.add(rustle(1.5, 0.7, 60, 1200, 6000, 7), 27.45, 0.01)
# 7. the desert
for at in steps(29.0, 30.55, 1.15, STRIDE(0.8)): fx.add(footstep(0.8, False), at, 0.018)
fx.add(rolling(1.55, 0.9, 47), 29.0, 0.016)
# 8. the ice: two of them crunching along, their sleds scraping behind
for ph, pan in ((0.5, -0.2), (0.85, 0.25)):
    for at in steps(30.55, 34.3, 0.9, STRIDE(0.62), ph): fx.add(snowstep(0.8), at, 0.02, pan=pan)
fx.add(scrape(3.75, 1.0), 30.55, 0.014, pan=-0.1); fx.add(scrape(3.75, 1.0, 42), 30.55, 0.011, pan=0.3)
# 10. the shore: the goggles go on, then they wade in
fx.add(snap(1.0), 37.3, 0.03, pan=0.1)
for at in steps(37.55, 38.65, 0.8, STRIDE(0.7)): fx.add(splash(0.6), at, 0.012, pan=0.1)
for at in steps(37.65, 38.65, 0.8, STRIDE(0.7)): fx.add(splash(0.5), at, 0.01, pan=-0.2)
# 11, 13. swimming: a stroke each time a hand goes in (the splash sprites' own timing), the support boat idling
def strokes(t0, t1, phase, gain, pan):
    k = np.ceil(t0 * 2.2 + phase)
    while True:
        at = (k - phase) / 2.2
        if at >= t1: break
        fx.add(splash(0.9), at, gain * (1 if int(k) % 2 else 0.7), pan=pan); k += 1
strokes(38.65, 43.25, 0.0, 0.016, -0.15); strokes(38.65, 43.25, 0.8, 0.012, 0.25)
strokes(47.85, 50.55, 0.0, 0.018, 0.0)
fx.add(putter(4.6, 1.0), 38.65, 0.01, pan=-0.5); fx.add(putter(2.7, 1.0), 47.85, 0.008, pan=-0.3)
fx.add(gull(0.8), 48.9, 0.004, pan=0.5)
# 12. the decades: a post sweeps past the lens at each wipe; his steps change with the ground; a tick for every year
for at in (44.05, 44.85, 45.65, 46.45): fx.add(whoosh(0.36, 1.0), at - 0.2, 0.03, pan=-0.3)
segs = [(43.25, 44.05, 'gravel'), (44.05, 44.85, 'snow'), (44.85, 45.65, 'gravel'), (45.65, 46.45, 'gravel'), (46.45, 47.25, 'grass')]
for a, b, kind in segs:
    for at in steps(a, b, 1.2, STRIDE(0.8)):
        fx.add(snowstep(0.7) if kind == 'snow' else leafstep(0.6) if kind == 'grass' else footstep(0.8, False), at, 0.016)
fx.add(rolling(0.8, 0.9, 48), 43.25, 0.014)
for k in range(1, 29): fx.add(tick(0.6), 43.35 + (k - 0.5) / 28 * 3.4, 0.006, pan=-0.4)
fx.add(gull(0.7), 47.35, 0.004, pan=0.6)
# 14. Hull: his steps, the latch and the door, her steps, then the street erupts
for at in steps(50.55, 53.85, 1.25, STRIDE(0.8)): fx.add(footstep(0.8, False), at, 0.02, pan=0.2)
fx.add(latch(1.0), 51.5, 0.05, pan=-0.1); fx.add(creak(0.7, 1.0), 51.6, 0.012, pan=-0.1)
for at in steps(52.2, 53.45, 0.9, STRIDE(0.6) * 0.8): fx.add(footstep(0.6), at, 0.012, pan=-0.1)
fx.add(cheer(5.45, 1.0) * env_pts([(0, 0.25), (3.3, 0.35), (3.45, 1.0), (4.6, 0.8), (5.45, 0.5)], int(5.45 * SR)), 50.55, 0.1)
fx.add(claps(5.45, 1.0) * env_pts([(0, 0.2), (3.35, 0.3), (3.5, 1.0), (5.45, 0.7)], int(5.45 * SR)), 50.55, 0.05, pan=0.2)
# 15-16. the numbers and the end card
fx.add(whoosh(0.5, 0.8), 55.8, 0.02); fx.add(whoosh(0.4, 0.6), 64.5, 0.012)
# overlay graphics
EV = json.load(open('events.json'))
for e in EV:
    k, at = e['kind'], e['t']
    if k == 'title': fx.add(paper(0.6, 0.35), at, 0.01, pan=0.1)
    elif k == 'hdr': fx.add(whoosh(0.35, 0.8), at - 0.18, 0.008)
    elif k == 'tick': fx.add(tick(0.4 if e.get('soft') else 0.7), at, 0.007 if e.get('soft') else 0.012, pan=-0.4)
    elif k in ('chip', 'card'): fx.add(paper(0.6, 0.25), at, 0.007)
    elif k == 'big': fx.add(whoosh(0.3, 0.8), at - 0.15, 0.015)
    elif k == 'end': fx.add(paper(0.7, 0.4), at - 0.1, 0.012)
fx.y = reverb(fx.y, 1.2, 0.12, seed=7)

# ================= AMBIENCE (per scene, crossfaded at the cuts) =================
amb = np.zeros((2, N)); t_all = tt(N); F = 0.3
def span_env(a, b, v=1.0):
    p = [(a, v)] if a <= 0 else [(a, 0), (a + F, v)]
    p += [(b, v), (b + F, 0)] if b < DUR else [(DUR, v)]
    return env_pts(p)
def bed(x_st, spans, gain): amb[:] += x_st * sum(span_env(a, b, 1.0) * v for a, b, v in spans) * gain
def st2(f): return np.stack([norm(f(0)), norm(f(1))])
gust = 0.55 + 0.45 * np.sin(2 * np.pi * 0.13 * t_all) * np.sin(2 * np.pi * 0.047 * t_all + 1)
wind = st2(lambda s: filt(nz(N), 150, 1800)) * gust
howl = st2(lambda s: filt(nz(N), 480 + 30 * s, 900 + 40 * s, 2)) * gust ** 2
bed(wind, [(12.4, 18.4, 0.8), (18.4, 23.85, 0.7), (23.85, 27.45, 1.4), (29.0, 30.55, 0.6), (30.55, 34.3, 1.3), (36.4, 38.65, 0.6), (43.25, 47.85, 0.7), (64.7, DUR, 0.25)], 0.022)
bed(howl, [(30.55, 34.3, 1.0), (23.85, 27.45, 0.5)], 0.012)
town = st2(lambda s: filt(nz(N), 60, 700)) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.07 * t_all))
bed(town, [(0, 5.55, 1.0), (50.55, 56.0, 0.9), (64.7, DUR, 0.7)], 0.02)
birds = np.zeros(N)
for at in np.arange(0.4, 5.3, 1.3): b = lark(1.0, 0.9, int(at * 10)); i = int(at * SR); birds[i:i + len(b)] += b * 0.5
for at in np.arange(65.0, 69.5, 1.7): b = lark(1.0, 0.7, int(at * 10)); i = int(at * SR); birds[i:i + len(b)] += b * 0.3
amb += pan_st(birds, 0.3) * 0.006
def span_bed(gen, a, b, shift):   # a stereo bed that exists only from a to b (exact sample counts)
    i0, i1 = int(round(a * SR)), int(round(b * SR)); x = gen(b - a + 0.05)[:i1 - i0]; x = np.pad(x, (0, i1 - i0 - len(x)))
    out = np.zeros((2, N)); out[0, i0:i1] = x; out[1, i0:i1] = np.roll(x, shift); return out
rn = span_bed(rain, 23.85, 27.75, 900)
bed(rn, [(23.85, 27.45, 1.0)], 0.03)
jg = span_bed(insects, 27.45, 29.3, 700)
bed(jg, [(27.45, 29.0, 1.0)], 0.016)
cc = span_bed(cicadas, 29.0, 30.85, 500)
bed(cc, [(29.0, 30.55, 1.0)], 0.008)
sea = np.stack([waves(DUR, 1.0, 5.0, 61), waves(DUR, 1.0, 5.6, 62, phase=0.4)])
bed(sea, [(36.4, 38.65, 0.8), (38.65, 43.25, 1.0), (47.85, 50.55, 1.0), (46.45, 47.85, 0.35)], 0.02)
drone = st2(lambda s: filt(nz(N), 30, 160))
bed(drone, [(5.55, 12.4, 0.5), (34.3, 36.4, 1.0), (56.0, 64.7, 0.5)], 0.03)

# ================= MIX =================
# the original narration with the newer 'not knowing...' take of the opening line spliced in (0-5.36 s)
voice = load('narration.wav')[:N]; voice = np.pad(voice, (0, N - len(voice)))
hop = 441; fr = N // hop; rms = np.sqrt((voice[:fr * hop].reshape(fr, hop) ** 2).mean(1))
act = np.clip((20 * np.log10(rms + 1e-6) + 42) / 14, 0, 1); env = np.zeros(fr); y = 0
for i, a in enumerate(act): y += (0.5 if a > y else 0.035) * (a - y); env[i] = y
duckv = np.interp(np.arange(N), np.arange(fr) * hop, env)
def level(x):
    m = x if x.ndim == 1 else x.mean(0); a = np.abs(m); return 20 * np.log10(np.sqrt((m[a > 1e-4] ** 2).mean()) + 1e-9)
v_db = level(voice); m_db = level(music)
music_g = 10 ** ((v_db - 13 - m_db) / 20)        # music ~13 dB under the voice in the gaps, ~17 dB under while he speaks
fx.y *= 2.5; amb *= 2.0                           # sound effects about 8 dB and ambience about 6 dB louder than first built, so they read under the voice
mix = np.stack([voice, voice]) * 0.95 + music * music_g * (1 - 0.38 * duckv) + fx.y * (1 - 0.2 * duckv) + amb * (1 - 0.25 * duckv)
fo = int(1.2 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
sc = 0.89 / pk
np.savez('stems.npz', music=(music * music_g * (1 - 0.38 * duckv) * sc).astype(np.float32), fx=(fx.y * sc).astype(np.float32), amb=(amb * sc).astype(np.float32), voice=(voice * 0.95 * sc).astype(np.float32))
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')

# The Christmas Truce (1914) short: original score + sound design + ambience, mixed under the narration.
# Everything is synthesized from scratch with numpy (no samples, no third-party music). Output: mix_raw.wav
import numpy as np, json, subprocess

SR = 44100
DUR = 57.0
N = int(DUR * SR)
rng = np.random.default_rng(1914)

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
# ================= THE CHRISTMAS TRUCE: score, carols, sound design =================
# Everything is synthesized here with numpy: no samples, no recordings. The two carols are public-domain melodies
# (Gruber's "Stille Nacht", 1818, and "Adeste Fideles"), sung by formant-synthesized male voices whose syllables are
# timed from carols.json, the same file that drives the singers' mouths on screen.
CAROL = json.load(open('carols.json'))
STRIDE = lambda k: 2 * 0.74 * np.sin(0.48 * k)
def mid(m): return 440.0 * 2 ** ((m - 69) / 12)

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

# ---------------- the singing voices ----------------
FORM = {'a': [730, 1090, 2440, 3400], 'e': [530, 1840, 2480, 3400], 'i': [300, 2200, 2950, 3500], 'o': [570, 840, 2410, 3400], 'u': [320, 870, 2240, 3300]}
BW = [90, 110, 160, 250]; FG = [1.0, 0.55, 0.22, 0.1]
ONSET = {'Stil': 'st', 'le': 'l', 'Nacht': 'n', 'hei': 'h', 'li': 'l', 'ge': 'g', 'Al': '', 'les': 'l', 'schläft': 'sch', 'ein': '', 'sam': 's', 'wacht': 'w',
         'O': '', 'come': 'k', 'all': '', 'ye': 'y', 'faith': 'f', 'ful': 'f', 'joy': 'j', 'and': '', 'tri': 't', 'um': '', 'phant': 'f'}
CODA = {'Nacht': 'cht', 'wacht': 'cht', 'schläft': 'ft', 'les': 's', 'faith': 'th', 'phant': 't', 'sam': 'm', 'come': 'm', 'um': 'm'}
def noise_burst(kind, r):
    if kind in ('st', 's'): d, lo, hi, g = 0.09, 3800, 10000, 0.22
    elif kind == 'sch': d, lo, hi, g = 0.1, 1800, 6000, 0.22
    elif kind in ('k', 'g', 't'): d, lo, hi, g = 0.025, 1200, 6000, 0.3 if kind != 'g' else 0.15
    elif kind in ('f', 'th'): d, lo, hi, g = 0.07, 1500, 8000, 0.1
    elif kind == 'h': d, lo, hi, g = 0.06, 600, 4000, 0.06
    elif kind == 'cht': d, lo, hi, g = 0.11, 1400, 4500, 0.14
    elif kind == 'ft': d, lo, hi, g = 0.08, 1500, 8000, 0.1
    else: return None, 0
    n = int(d * SR); t = tt(n); x = filt(r.standard_normal(n), lo, hi) * np.sin(np.pi * t / d) ** (0.5 if d > 0.05 else 0.2)
    if kind in ('k', 'g', 't'): x = filt(r.standard_normal(n), lo, hi) * np.exp(-t * 120)
    return x / (np.abs(x).max() + 1e-9), g
def singer(notes, detune=0.0, delay=0.0, fscale=1.0, vibr=5.5, seed=0, harm=False, vel=1.0, tail=0.35):
    """one male voice singing a list of carol notes; returns (signal, start time)"""
    r = np.random.default_rng(seed)
    T0 = notes[0]['t0'] - 0.15 + delay; T1 = notes[-1]['t1'] + tail + delay; n = int((T1 - T0) * SR); t = tt(n) + T0
    # pitch: note steps, smoothed into short glides, with vibrato that grows on held notes and a slow wander
    f = np.full(n, mid(notes[0]['m']))
    since = np.zeros(n)
    for k, nt in enumerate(notes):
        a = int((nt['t0'] + delay - T0) * SR); m = nt['m']
        if harm:   # a diatonic third below in C major
            sc = [0, 2, 4, 5, 7, 9, 11]; pc = m % 12; oc = m - pc; i = min(range(7), key=lambda j: abs(sc[j] - pc)); i2 = i - 2
            m = oc + (sc[i2] if i2 >= 0 else sc[i2 + 7] - 12)
        f[a:] = mid(m + detune / 100); since[a:] = tt(n - a)
    w = int(0.045 * SR); f = np.convolve(np.pad(f, (w, w), mode='edge'), np.ones(w) / w, mode='same')[w:-w]
    vib = 0.006 * np.clip((since - 0.25) / 0.35, 0, 1) * np.sin(2 * np.pi * vibr * t + r.uniform(0, 6))
    drift = 0.003 * filt(r.standard_normal(n), None, 3, 1) / 0.05
    f = f * (1 + vib + np.clip(drift, -0.004, 0.004))
    ph = np.cumsum(f) / SR; p = ph % 1
    g = np.where(p < 0.4, 0.5 * (1 - np.cos(np.pi * p / 0.4)), np.where(p < 0.56, np.cos(np.pi * (p - 0.4) / 0.32), 0.0))   # Rosenberg glottal pulse
    src = np.diff(g, prepend=g[0]) * SR / f.mean() + 0.06 * filt(r.standard_normal(n), 500, 6000) * (p < 0.5)
    # vowels: formant bank per note, overlap-added with short crossfades
    out = np.zeros(n); xf = int(0.04 * SR)
    for k, nt in enumerate(notes):
        a = max(0, int((nt['t0'] + delay - T0) * SR) - xf); b = min(n, int(((notes[k + 1]['t0'] if k + 1 < len(notes) else nt['t1'] + tail) + delay - T0) * SR) + xf)
        s = src[a:b]; y = np.zeros(b - a)
        for F, B, G in zip(FORM[nt['v']], BW, FG): y += G * filt(s, F * fscale - B, F * fscale + B, 2)
        wdw = np.ones(b - a); L = min(xf, (b - a) // 2); wdw[:L] = np.linspace(0, 1, L); wdw[-L:] = np.linspace(1, 0, L)
        out[a:b] += y * wdw
    # loudness: syllables swell a little, dip for the consonants between them, the last note dies away
    env = np.zeros(n); sy = [k for k, nt in enumerate(notes) if nt['first']]
    for j, k in enumerate(sy):
        s0 = notes[k]['t0'] + delay; s1 = (notes[sy[j + 1]]['t0'] if j + 1 < len(sy) else notes[-1]['t1'] + tail * 0.6) + delay
        dip = 0.035 if ONSET.get(notes[sy[j + 1]]['syl'] if j + 1 < len(sy) else '', '') == '' else 0.075
        tk = t[(t >= s0 - 0.01) & (t < s1)] - s0; L = s1 - s0
        e = np.minimum(1, (tk + 0.01) / 0.07) * np.minimum(1, np.maximum(0, (L - tk) / dip)) * (0.85 + 0.15 * np.minimum(1, tk / max(0.2, L * 0.6)))
        env[(t >= s0 - 0.01) & (t < s1)] = e
    out *= env * vel
    out = out / (np.abs(out).max() + 1e-9)
    # consonants: at each syllable's start, and the codas at its end
    for j, k in enumerate(sy):
        syl = notes[k]['syl']; s0 = notes[k]['t0'] + delay; s1 = (notes[sy[j + 1]]['t0'] if j + 1 < len(sy) else notes[-1]['t1'] + tail * 0.4) + delay
        x, gg = noise_burst(ONSET.get(syl, ''), r)
        if x is not None:
            i = int((s0 - T0) * SR) - (len(x) if ONSET[syl] not in ('k', 'g', 't') else 0); i = max(0, i); out[i:i + len(x)] += gg * x[:n - i]
        cd = CODA.get(syl, '')
        if cd in ('cht', 'ft', 's', 'th'):
            x, gg = noise_burst(cd if cd != 's' else 's', r); i = int((s1 - T0) * SR) - len(x) - int(0.02 * SR); i = max(0, i); out[i:i + len(x)] += gg * 0.8 * x[:n - i]
            if cd in ('cht', 'ft'): x, gg = noise_burst('t', r); i2 = i + len(x) - int(0.01 * SR); out[i2:i2 + len(x)] += 0.12 * x[:max(0, n - i2)]
        elif cd == 't':
            x, gg = noise_burst('t', r); i2 = int((s1 - T0) * SR) - int(0.04 * SR); out[i2:i2 + len(x)] += 0.15 * x[:max(0, n - i2)]
    return filt(out, 90, 9000, 2), T0
def choir(bus, notes, voices, gain, pan0=0.0, spread=0.5, fade=None):
    for v, (det, dl, fs, vr, sd, hm, vel) in enumerate(voices):
        x, T0 = singer(notes, det, dl, fs, vr, sd, hm, vel)
        if fade:   # fade out over [a, b] (absolute times)
            a, b = fade; tx = tt(len(x)) + T0; x = x * np.clip((b - tx) / (b - a), 0, 1)
        bus.add(x, T0, gain, pan=pan0 + spread * (v / max(1, len(voices) - 1) - 0.5) * 2 if len(voices) > 1 else pan0)

DE = CAROL['de']; JOIN = CAROL['de_join']; EN = CAROL['en']
de_bus = Bus()
choir(de_bus, DE, [(0, 0, 1.0, 5.4, 1, False, 1.0)], 1.0, pan0=0.05)                                  # he starts alone
de_rest = [nt for nt in DE if nt['t0'] >= JOIN - 1e-6]
choir(de_bus, de_rest, [(-9, 0.025, 0.96, 5.8, 2, False, 0.85), (7, -0.02, 1.04, 5.1, 3, False, 0.85), (12, 0.04, 0.98, 6.0, 4, False, 0.8), (-4, 0.015, 1.02, 5.6, 5, True, 0.7)], 0.85, 0.0, 0.6)
de_close = reverb(de_bus.y, 0.9, 0.12, seed=11, lo=200, hi=6000)
de_far = reverb(np.stack([filt(c, 150, 2000, 2) for c in de_bus.y]), 2.6, 0.55, seed=12, lo=150, hi=2500)
k_close = env_pts([(0, 1), (24.32, 1), (24.48, 0), (DUR, 0)])
carols = de_close * k_close + de_far * 0.45 * (1 - k_close)
en_bus = Bus()
choir(en_bus, EN, [(0, 0, 1.0, 5.3, 21, False, 1.0), (-8, 0.03, 0.95, 5.9, 22, False, 0.9), (9, -0.02, 1.05, 5.0, 23, False, 0.9), (4, 0.045, 0.99, 6.1, 24, True, 0.75)], 0.95, -0.05, 0.6, fade=(28.2, 28.95))
carols += reverb(en_bus.y, 1.4, 0.25, seed=13, lo=200, hi=6000)

# ================= SCORE: original underscore in A minor / C major; the carol tunes are the public-domain originals =================
mus = Bus()
def chord(notes, at, dur, gain, att=0.6, rel=0.8, bright=1500, pan=0.0): mus.add(strings(notes, dur, 1.0, att, rel, bright), at, gain, pan=pan)
def line(fn, notes, gain, pan=0.0):
    for at, nm, d in notes: mus.add(fn(hz(nm), d), at, gain, pan=pan)
# --- 0-5.55  the hook: a cold A minor, then a music box of C major on "celebrating Christmas" ---
chord(['A2', 'E3', 'A3', 'C4'], 0.0, 3.1, 0.05, 1.2, 0.6, 1100)
mus.add(timp(hz('A1'), 0.7, 1.8), 1.34, 0.05); mus.add(boom(2.0, 0.6, 50, 26), 1.34, 0.05)
chord(['C3', 'G3', 'C4', 'E4'], 2.85, 2.0, 0.06, 0.4, 0.7, 2200)
line(celesta, [(2.95, 'E5', 1.5), (3.15, 'G5', 1.5), (3.35, 'C6', 1.5), (3.55, 'B5', 1.5), (3.76, 'G5', 1.8), (4.05, 'E6', 1.8)], 0.05, pan=0.2)
mus.add(swell_cym(0.9, 1.0), 2.9, 0.012)
chord(['A2', 'E3', 'C4', 'E4'], 4.6, 1.3, 0.06, 0.15, 0.5, 1300); mus.add(troll(hz('E2'), 0.9, 0.1, 0.6), 4.65, 0.03)
# --- 5.55-11.05  the front from the air: low strings, a slow lament, guns on "battlefield" ---
chord(['A1', 'E2', 'A2', 'C3'], 5.55, 2.9, 0.08, 0.5, 0.6, 900); chord(['F1', 'C2', 'F2', 'A2'], 8.3, 1.75, 0.08, 0.4, 0.4, 900)
chord(['E1', 'B1', 'E2', 'G#2'], 9.95, 1.4, 0.09, 0.1, 0.5, 1100)
line(lambda f, d: strings([f], d, 1.0, 0.25, 0.3, 1800, 0.006), [(5.7, 'A3', 1.3), (7.0, 'C4', 0.8), (7.8, 'B3', 0.55), (8.35, 'A3', 1.6), (9.95, 'G#3', 1.1)], 0.055, pan=-0.15)
mus.add(timp(hz('E2'), 1.0, 2.0), 9.96, 0.08); mus.add(brass(['E2', 'B2', 'E3'], 1.0, 1.0, 0.03, 0.6, 1500), 9.96, 0.05)
# --- 11.05-17.6  freezing trenches, facing each other: a thin high note over low strings ---
mus.add(strings(['E5'], 6.4, 1.0, 1.0, 0.8, 3200, 0.002), 11.1, 0.022, pan=0.25)
chord(['A1', 'E2', 'A2'], 11.05, 3.9, 0.06, 0.6, 0.5, 700); chord(['F1', 'C2', 'F2', 'A2'], 14.85, 1.5, 0.06, 0.3, 0.4, 800); chord(['D2', 'A2', 'D3', 'F3'], 16.3, 1.5, 0.06, 0.3, 0.5, 900)
for x, nm in [(13.56, 'B6'), (13.72, 'E6'), (13.9, 'F#6')]: mus.add(celesta(hz(nm), 1.6, 0.6), x, 0.02, pan=0.3)
mus.add(timp(hz('D2'), 0.6, 1.4), 16.3, 0.04)
# --- 17.6-20.95  Christmas Eve: a harp, a celesta note for every candle, a swell into the song ---
chord(['C3', 'G3', 'C4', 'E4'], 17.6, 3.0, 0.04, 0.9, 0.9, 1500)
for k, nm in enumerate(['C3', 'G3', 'C4', 'E4', 'G4', 'C5']): mus.add(harp(hz(nm), 2.0), 17.62 + k * 0.17, 0.05, pan=-0.2)
for k, nm in enumerate(['C5', 'D5', 'E5', 'G5', 'A5', 'C6', 'D6', 'E6']): mus.add(celesta(hz(nm), 1.4, 0.8), 17.9 + k * 0.3 + 0.12, 0.028, pan=0.25 - 0.06 * k)
chord(['F2', 'C3', 'A3', 'C4'], 19.25, 0.95, 0.045, 0.3, 0.4, 1500); chord(['G2', 'D3', 'B3', 'F4'], 20.1, 0.8, 0.04, 0.2, 0.55, 1500)
mus.add(swell_cym(1.0, 1.0), 19.4, 0.01)
# --- 20.95-27.43  "Stille Nacht": the orchestra only holds the harmony under the singers ---
EI = 0.27
for at, ch, d, g in [(20.95, ['C2', 'G2', 'E3'], 1.62, 0.025), (22.57, ['C2', 'G2', 'C3', 'E3'], 1.62, 0.035), (24.19, ['G1', 'D2', 'F3', 'B3'], 1.62, 0.035), (25.81, ['C2', 'G2', 'C3', 'E3'], 1.7, 0.035)]:
    mus.add(pad(ch, d + 0.4, 1.0, 0.5, 0.6), at, g)
for b, (at, ch) in enumerate([(22.57, ['C3', 'G3', 'E4']), (24.19, ['G2', 'F3', 'B3']), (25.81, ['C3', 'G3', 'E4'])]):
    for k in range(6): mus.add(harp(hz(ch[[0, 1, 2, 1, 2, 1][k]]), 1.2, 0.7), at + k * EI, 0.022, pan=-0.25)
# --- 26.75-34.25  "Adeste Fideles": the British sing it back; at dawn the orchestra takes up the tune and builds to the meeting ---
Q = 0.5
ADE = [(26.75, 'C', 1), (27.25, 'C', 1), (27.75, 'C', 1), (28.25, 'C', 1), (28.75, 'G', 1), (29.25, 'G', 2), (30.25, 'C', 1), (30.75, 'G', 1), (31.25, 'C', 1), (31.75, 'F', 1), (32.25, 'C', 2), (33.25, 'G', 2)]
CHS = {'C': ['C2', 'G2', 'C3', 'E3', 'G3'], 'G': ['G1', 'D2', 'G2', 'B2', 'D3'], 'F': ['F1', 'C2', 'F2', 'A2', 'C3'], 'Am': ['A1', 'E2', 'A2', 'C3', 'E3']}
for at, c, beats in ADE:
    k = np.clip((at - 26.75) / 6.5, 0, 1)
    chord(CHS[c], at, beats * Q + 0.08, 0.03 + 0.06 * k, 0.08, 0.12, 1300 + 1500 * k)
    if at >= 28.25: mus.add(brass([hz(CHS[c][0]) / 1, hz(CHS[c][2])], beats * Q, 1.0, 0.05, 0.12, 1200), at, 0.012 + 0.03 * k)
for nt in EN:   # violins carry the tune an octave up once the voices fade, horns join on "joyful"
    if nt['t0'] >= 28.2: mus.add(strings([mid(nt['m'] + 12)], nt['t1'] - nt['t0'] + 0.06, 1.0, 0.05, 0.1, 3000, 0.006), nt['t0'], 0.04 + 0.03 * np.clip((nt['t0'] - 28.2) / 5, 0, 1), pan=0.15)
    if nt['t0'] >= 30.2: mus.add(horn(mid(nt['m']), nt['t1'] - nt['t0'] + 0.05), nt['t0'], 0.04, pan=-0.15)
mus.add(troll(hz('G2'), 1.45, 0.1, 0.9), 31.8, 0.05); mus.add(swell_cym(1.4, 1.0), 31.85, 0.03)
mus.add(timp(hz('G2'), 1.0, 1.0), 33.25, 0.07)
# --- 34.25-38.6  the handshake resolves to C; gifts, food, old friends ---
chord(['C2', 'G2', 'C3', 'E3', 'G3', 'C4', 'E4'], 34.25, 2.2, 0.1, 0.03, 1.4, 3000); mus.add(brass(['C2', 'G2', 'C3', 'E3'], 1.6, 1.0, 0.04, 1.0, 2400), 34.25, 0.06)
mus.add(timp(hz('C2'), 1.0, 2.0), 34.25, 0.09); mus.add(cymbal(0.8, 3.0), 34.25, 0.03)
chord(['A1', 'E2', 'C3', 'E3'], 35.8, 0.95, 0.06, 0.4, 0.4, 1500); chord(['F1', 'C2', 'A2', 'C3'], 36.7, 0.75, 0.06, 0.3, 0.4, 1500)
chord(['G1', 'D2', 'B2', 'D3'], 37.4, 0.4, 0.06, 0.2, 0.3, 1600); chord(['C2', 'G2', 'C3', 'E3', 'G3'], 37.7, 1.1, 0.07, 0.1, 0.6, 2000)
line(lambda f, d: horn(f, d), [(35.8, 'E4', 0.85), (36.7, 'C4', 0.65), (37.4, 'D4', 0.3), (37.7, 'C4', 0.9)], 0.04)
for k, nm in enumerate(['G5', 'E5', 'C5', 'A4', 'C5', 'F5', 'A5', 'G5', 'E5', 'G5', 'C6']): mus.add(celesta(hz(nm), 1.0, 0.6), 35.85 + k * 0.25, 0.018, pan=0.25)
# --- 38.6-42.6  football: pizzicato, glockenspiel and brushes, a hit for the goal ---
BAR = 0.8; FB = ['C', 'F', 'G', 'C', 'C']
ROOTS = {'C': ('C2', 'G2', ['E3', 'G3', 'C4']), 'F': ('F2', 'C3', ['F3', 'A3', 'C4']), 'G': ('G2', 'D3', ['D3', 'G3', 'B3'])}
for b, c in enumerate(FB):
    x0 = 38.6 + b * BAR; r0, r1, up = ROOTS[c]
    if x0 >= 42.55: break
    mus.add(pizz(hz(r0), 1.0), x0, 0.07, pan=-0.1); mus.add(pizz(hz(r1), 0.8), x0 + BAR / 2, 0.06, pan=-0.1)
    for k in (1, 3): mus.add(pizz(hz(up[0]), 0.6), x0 + k * BAR / 4, 0.035, pan=0.2); mus.add(pizz(hz(up[2]), 0.6), x0 + k * BAR / 4, 0.03, pan=0.25)
    for k in range(4): mus.add(brushes(0.7 if k % 2 else 0.45), x0 + k * BAR / 4, 0.018, pan=0.3)
GL = ['G5', 'E5', 'G5', 'C6', 'A5', 'F5', 'A5', 'C6', 'B5', 'G5', 'D6', 'B5', 'C6', 'G5', 'E5', 'G5']
for k, nm in enumerate(GL): mus.add(glock(hz(nm), 0.9), 38.6 + k * 0.2, 0.03, pan=0.3)
for k, nm in enumerate(['E5', 'G5', 'A5', 'G5', 'E5', 'D5', 'C5', 'D5']): mus.add(glock(hz(nm), 0.9), 41.8 - 0.2 * 8 + k * 0.2, 0.025, pan=0.3)
mus.add(woodblock(1.0), 39.32, 0.03); mus.add(woodblock(0.8, 1200), 41.85, 0.03)
mus.add(brass(['C3', 'E3', 'G3', 'C4'], 1.2, 1.0, 0.02, 0.8, 3000), 42.25, 0.08); mus.add(cymbal(1.0, 2.6), 42.25, 0.04); mus.add(timp(hz('C2'), 1.0, 1.6), 42.25, 0.08)
# --- 42.6-44.65  rising over the game: the Adeste tune broad and high, then gone ---
chord(['C2', 'G2', 'C3', 'E3', 'G3', 'C4'], 42.55, 2.05, 0.08, 0.3, 0.9, 2600); chord(['F2', 'C3', 'A3', 'C4', 'F4'], 43.45, 1.15, 0.05, 0.4, 0.8, 2400)
line(lambda f, d: strings([f, f * 2], d, 1.0, 0.15, 0.3, 3200, 0.006), [(42.6, 'C5', 0.6), (43.2, 'G5', 0.7), (43.9, 'E5', 0.7)], 0.045, pan=0.1)
mus.add(celesta(hz('C7'), 1.6, 0.6), 43.24, 0.015, pan=0.3)
# --- 44.65-47.65  the next day: no music, only a cold drone; the guns on "fighting" ---
mus.add(pad(['A1', 'E2'], 3.2, 1.0, 1.2, 0.8), 44.75, 0.05)
mus.add(brass(['A1', 'E2', 'A2'], 1.3, 1.0, 0.03, 0.9, 1200), 46.26, 0.06); mus.add(timp(hz('A1'), 1.0, 2.0), 46.26, 0.09); mus.add(boom(2.5, 1.0, 55, 25), 46.26, 0.06)
# --- 47.65-57  the narrator by the tree: "Stille Nacht" once more, on celesta and strings, to the last chord ---
E2 = 0.33
SN = [(0, 'G4', 1.5), (1.5, 'A4', 0.5), (2, 'G4', 1), (3, 'E4', 3), (6, 'G4', 1.5), (7.5, 'A4', 0.5), (8, 'G4', 1), (9, 'E4', 3), (12, 'D5', 2), (14, 'D5', 1), (15, 'B4', 3), (18, 'C5', 2), (20, 'C5', 1), (21, 'G4', 4.5)]
S0 = 48.0
for b, nm, d in SN: mus.add(celesta(hz(nm), 2.4, 0.9), S0 + b * E2, 0.05, pan=0.15)
for b, nm, d in SN: mus.add(strings([hz(nm)], d * E2 + 0.1, 1.0, 0.12, 0.3, 2400, 0.006), S0 + b * E2, 0.03 if b < 12 else 0.045, pan=-0.1)
for at, ch, d, g in [(S0, ['C2', 'G2', 'C3', 'E3'], 4.0, 0.05), (S0 + 4.0, ['C2', 'G2', 'C3', 'E3'], 2.0, 0.055), (S0 + 6.0, ['G1', 'D2', 'F3', 'B3'], 2.0, 0.065), (S0 + 8.0, ['C2', 'G2', 'C3', 'E3', 'G3', 'C4'], 57.0 - S0 - 8.0, 0.075)]:
    chord(ch, at, d + 0.15, g, 0.5, 0.6 if at < S0 + 8 else 2.4, 1400 if at < S0 + 8 else 2000)
for k in range(12): mus.add(harp(hz(['C3', 'G3', 'E4', 'G3'][k % 4]), 1.4, 0.6), S0 + k * 2 * E2, 0.02, pan=-0.25)
mus.add(horn(hz('E4'), 2.0, 0.8), S0 + 6.0, 0.03); mus.add(horn(hz('C4'), 3.0, 0.8), S0 + 8.0, 0.035)
mus.add(timp(hz('C2'), 0.6, 2.4), S0 + 8.0, 0.05); mus.add(swell_cym(1.2, 0.8), S0 + 6.8, 0.012)
music = reverb(mus.y, 2.6, 0.32, seed=5)

# ================= SOUND EFFECTS =================
fx = Bus()
def far_boom(vel=1.0, seed=0):  # artillery miles away: a dull thud and a long rolling rumble
    r = np.random.default_rng(seed); n = int(3.5 * SR); t = tt(n)
    x = np.sin(2 * np.pi * np.cumsum(45 * (1 + 0.5 * np.exp(-t * 8))) / SR) * np.exp(-t * 3) + 0.8 * filt(r.standard_normal(n), 30, 300) * np.exp(-t * 1.3) * np.minimum(1, t / 0.08)
    return vel * norm(filt(x, 25, 500)) * np.minimum(1, t / 0.01)
def flare_launch(vel=1.0):  # a Very pistol pop, then the hiss of the climbing flare
    n = int(2.4 * SR); t = tt(n); pop = filt(nz(n), 300, 4000) * np.exp(-t * 60) + 0.6 * np.sin(2 * np.pi * 140 * t) * np.exp(-t * 40)
    hissx = filt(nz(n), 2500, 9000) * np.clip(t / 0.2, 0, 1) * np.exp(-t * 1.2) * 0.25
    return vel * norm(pop + hissx)
def snowstep(vel=1.0, seed=0):  # a boot in frozen snow: a short crisp crunch
    r = np.random.default_rng(seed); n = int(0.16 * SR); t = tt(n)
    x = filt(r.standard_normal(n), 300, 5000) * np.exp(-t * 30) * (0.5 + 0.5 * (r.random(n) > 0.55)) + 0.4 * np.sin(2 * np.pi * 70 * t) * np.exp(-t * 50)
    return vel * norm(x) * np.minimum(1, t / 0.004)
def boardstep(vel=1.0, seed=0):  # a boot on a duckboard
    r = np.random.default_rng(seed); n = int(0.14 * SR); t = tt(n)
    x = np.sin(2 * np.pi * 160 * t) * np.exp(-t * 40) + 0.5 * np.sin(2 * np.pi * 410 * t) * np.exp(-t * 60) + 0.4 * filt(r.standard_normal(n), 200, 2500) * np.exp(-t * 60)
    return vel * norm(x) * np.minimum(1, t / 0.002)
def rung(vel=1.0, seed=0):  # a hobnailed boot on a wooden rung, a creak after
    r = np.random.default_rng(seed); n = int(0.4 * SR); t = tt(n)
    x = np.sin(2 * np.pi * 220 * t) * np.exp(-t * 35) + 0.4 * filt(r.standard_normal(n), 800, 5000) * np.exp(-t * 80)
    cr = np.sin(2 * np.pi * np.cumsum(380 + 60 * np.sin(2 * np.pi * 7 * t)) / SR) * np.exp(-((t - 0.15) / 0.06) ** 2) * 0.25
    return vel * norm(x + cr)
def match_strike(vel=1.0):
    n = int(0.9 * SR); t = tt(n); scr = filt(nz(n), 1500, 9000) * np.exp(-t * 25) * (t < 0.12)
    fl = filt(nz(n), 200, 2500) * np.exp(-((t - 0.15) / 0.12) ** 2) * 0.8 + 0.15 * filt(nz(n), 300, 1500) * np.exp(-t * 3)
    return vel * norm(scr + fl)
def kick(vel=1.0):  # leather ball: a hollow thud
    n = int(0.3 * SR); t = tt(n); x = np.sin(2 * np.pi * np.cumsum(130 * (1 + 0.6 * np.exp(-t * 60))) / SR) * np.exp(-t * 22) + 0.4 * filt(nz(n), 300, 3000) * np.exp(-t * 90)
    return vel * norm(x) * np.minimum(1, t / 0.001)
def thud(vel=1.0):  # a body landing in snow
    n = int(0.5 * SR); t = tt(n); return vel * norm(filt(nz(n), 60, 1500) * np.exp(-t * 14) + 0.6 * np.sin(2 * np.pi * 60 * t) * np.exp(-t * 18))
def clink(vel=1.0, f=2100):
    n = int(0.5 * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for m, a, d in [(1, 1, 18), (2.4, 0.5, 25), (3.9, 0.3, 35)]))
def cloth(dur=0.35, vel=1.0):
    n = int(dur * SR); t = tt(n); return vel * norm(filt(nz(n), 400, 3500) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 9 * t)))) * np.sin(np.pi * t / dur) ** 1.5
def tick(vel=1.0):
    n = int(0.1 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 1600 * t) * np.exp(-t * 90) + 0.4 * filt(nz(n), 2000, 8000) * np.exp(-t * 200))
def hum_laugh(dur=0.9, vel=1.0, f0=120, seed=0):  # a closed-mouth chuckle: "hm-hm-hm" through the nose
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); f = f0 * (1 + 0.12 * np.exp(-t * 3)) * (1 + 0.01 * r.standard_normal())
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    pulses = np.clip(np.sin(2 * np.pi * r.uniform(5.5, 7) * t), 0, 1) ** 1.5
    return vel * norm(filt(x, 80, 700)) * pulses * np.exp(-t * 1.2)
def crow(vel=1.0, seed=0):
    r = np.random.default_rng(seed); n = int(0.35 * SR); t = tt(n); f = 520 * (1 - 0.25 * t / 0.35)
    src = 2 * ((np.cumsum(f) / SR) % 1) - 1 + 0.6 * r.standard_normal(n)
    return vel * norm(filt(src, 700, 1600, 2) + 0.5 * filt(src, 1800, 2600, 2)) * np.sin(np.pi * t / 0.35) ** 0.6
def walk_steps(dist, t0, t1, k=0.8, ease_fn=None):
    ts = np.linspace(t0, t1, 4000); u = (ts - t0) / (t1 - t0)
    ph = dist * u / STRIDE(k) * np.pi; out = []
    for j in range(1, len(ts)):
        if np.floor((ph[j] - np.pi / 2) / np.pi) > np.floor((ph[j - 1] - np.pi / 2) / np.pi): out.append(ts[j])
    return out

# hook: a flare far off, a gun on "war"
fx.add(flare_launch(0.6), 0.7, 0.012, pan=-0.4); fx.add(far_boom(1.0, 1), 1.36, 0.05, pan=-0.3)
# aerial: the guns on the horizon, with the flashes
for k, x in enumerate([9.85, 10.05, 10.3, 10.55]): fx.add(far_boom(1.0, 10 + k), x + 0.08, 0.07, pan=[-0.5, 0.1, 0.6, -0.1][k])
fx.add(far_boom(0.7, 20), 6.4, 0.04, pan=0.4)
# trench: the brazier, stamping feet, a cough of breath
fx.add(crackle(3.8, 1.0, 26, 3), 11.05, 0.025, pan=-0.2)
for k in range(30):
    x = 11.05 + (np.pi / 2 - 0.5 + k * np.pi) / 7
    if 11.05 < x < 14.85: fx.add(boardstep(0.6, k), x, 0.025, pan=0.1)
for x in (11.2, 12.3, 13.4, 11.7, 13.9): fx.add(filt(nz(int(0.5 * SR)), 300, 2500) * np.sin(np.pi * tt(int(0.5 * SR)) / 0.5) ** 2, x, 0.004, pan=-0.05)
# eve: a match struck, a soft flare for each candle
fx.add(match_strike(1.0), 17.72, 0.04, pan=0.1)
for k in range(8): fx.add(filt(nz(int(0.18 * SR)), 300, 2000) * np.exp(-tt(int(0.18 * SR)) * 25), 17.9 + 0.3 * k + 0.12, 0.012, pan=0.1)
# sing: three men walk up the duckboards to join
for (d, t0, t1, p) in [(2.85, 21.0, 22.45, -0.15), (2.85, 21.0, 22.5, -0.05), (2.1, 21.2, 22.4, 0.15)]:   # all three come along the trench from the far end
    for j, x in enumerate(walk_steps(d, t0, t1)): fx.add(boardstep(0.5, j), x, 0.016, pan=p)
# climbing out: boots on the rungs and the sandbags
for j, u in enumerate([0.3, 0.62, 0.95, 1.22, 1.55, 1.85]):
    fx.add(rung(0.8, j) if u < 1.5 else snowstep(0.8, j), 28.3 + u, 0.03, pan=0.0)
    if 29.95 + u < 31.6: fx.add(rung(0.8, j + 9) if u < 1.5 else snowstep(0.8, j + 9), 29.95 + u, 0.028, pan=0.05)
fx.add(cloth(0.4, 0.8), 28.5, 0.01); fx.add(cloth(0.4, 0.8), 30.2, 0.01)
# meeting: their steps in the snow, the handshake, the tin
for j, x in enumerate(walk_steps(2.99, 31.65, 33.15, 0.75)): fx.add(snowstep(0.8, j), x, 0.03, pan=0.1)
for j, x in enumerate(walk_steps(2.9, 31.65, 33.15, 0.75)): fx.add(snowstep(0.7, j + 40), x + 0.02, 0.025, pan=-0.1)
fx.add(cloth(0.5, 1.0), 33.38, 0.014); fx.add(cloth(0.35, 0.7), 34.35, 0.01)
fx.add(clink(0.7, 2300), 34.6, 0.008); fx.add(clink(1.0, 1900), 35.0, 0.012); fx.add(cloth(0.3, 0.6), 35.45, 0.008)
# food: paper round the chocolate, a chuckle all round (closed-mouth: they laugh with their shoulders on screen)
fx.add(rustle(0.5, 1.0, 120, 2500, 9000, 31), 36.55, 0.008); fx.add(rustle(0.35, 1.0, 120, 2500, 9000, 32), 37.0, 0.007)
for k, (x, f0) in enumerate([(37.78, 115), (37.85, 135), (37.92, 105), (38.0, 125)]): fx.add(hum_laugh(0.8, 1.0, f0, k), x, 0.012, pan=[-0.3, 0.3, -0.1, 0.15][k])
# football: the run-up, the kick, the roll, the trap; the run at goal, the shot, the dive, the cheer
for j, x in enumerate(walk_steps(1.6, 38.6, 38.97, 0.95)): fx.add(snowstep(0.7, j + 60), x, 0.02, pan=0.2)
fx.add(kick(1.0), 39.32, 0.05, pan=0.1)
rl = filt(nz(int(0.8 * SR)), 400, 3000) * np.linspace(1, 0.2, int(0.8 * SR)); fx.add(rl, 39.35, 0.005, pan=0.0)
fx.add(kick(0.5), 40.12, 0.03, pan=-0.1)
zD = lambda tt_: 2.0 + 2.2 * (1 - (1 - np.clip((tt_ - 40.6) / 1.25, 0, 1)) ** 1.6)
prev = 0
for x in np.arange(40.6, 41.5, 0.005):
    phs = (zD(x) - 2.0) / 1.3 * 2 * np.pi
    if np.floor(phs / np.pi) > prev: prev = np.floor(phs / np.pi); fx.add(snowstep(0.7, int(prev) + 80), x, 0.02, pan=0.0)
fx.add(kick(1.0), 41.85, 0.05); fx.add(thud(1.0), 42.3, 0.03, pan=-0.2); fx.add(kick(0.3), 42.2, 0.012, pan=0.1)
cheer = murmur(2.2, 1.0, 51, 14) * env_pts([(0, 0), (0.08, 1), (0.6, 0.8), (2.2, 0)], int(2.2 * SR)); fx.add(cheer, 42.27, 0.03)
# wide: the game goes on
fx.add(murmur(2.1, 1.0, 52, 10) * 0.6, 42.6, 0.012)
# the next day: steps back, a wave, the flare, the guns
for d, t0, t1, p in [(5.0, 44.65, 47.65, 0.2), (5.0, 44.65, 47.85, -0.2)]:
    for j, x in enumerate(walk_steps(d, t0, t1)): fx.add(snowstep(0.6, j + 100), x, 0.014, pan=p)
fx.add(flare_launch(1.0), 45.95, 0.02, pan=0.4)
for k, x in enumerate([46.3, 46.5, 46.9, 47.2]): fx.add(far_boom(1.0, 30 + k), x + 0.06, 0.06, pan=[-0.4, 0.2, 0.6, -0.6][k])
for x in (51.0, 52.6, 54.2): fx.add(far_boom(0.8, int(x)), x + 0.1, 0.04, pan=0.3)
for k, x in enumerate([29.0, 33.9, 36.9, 45.0]): fx.add(crow(1.0, k), x, 0.006, pan=[-0.6, 0.5, -0.4, 0.6][k])
# overlay graphics
EV = json.load(open('events.json'))
for e in EV:
    k, at = e['kind'], e['t']
    if k == 'title': fx.add(paper(0.6, 0.35), at, 0.01, pan=0.1)
    elif k == 'hdr': fx.add(whoosh(0.35, 0.8), at - 0.18, 0.01)
    elif k == 'tick': fx.add(tick(0.35 if e.get('soft') else 0.6), at, 0.008 if e.get('soft') else 0.013, pan=-0.4)
    elif k == 'chip': fx.add(paper(0.6, 0.25), at, 0.007)
    elif k == 'end': fx.add(paper(0.7, 0.4), at - 0.1, 0.014)
fx.y = reverb(fx.y, 1.6, 0.14, seed=7)

# ================= AMBIENCE (per scene, crossfaded at the cuts) =================
amb = np.zeros((2, N)); t_all = tt(N); F = 0.3
def span_env(a, b, v=1.0):
    p = [(a, v)] if a <= 0 else [(a, 0), (a + F, v)]
    p += [(b, v), (b + F, 0)] if b < DUR else [(DUR, v)]
    return env_pts(p)
def bed(x_st, spans, gain): amb[:] += x_st * sum(span_env(a, b, 1.0) * v for a, b, v in spans) * gain
gust = 0.55 + 0.45 * np.sin(2 * np.pi * 0.13 * t_all) * np.sin(2 * np.pi * 0.047 * t_all + 1)
wind = np.stack([norm(filt(nz(N), 150, 1800)), norm(filt(nz(N), 150, 1800))]) * gust
howl = np.stack([norm(filt(nz(N), 500, 900, 2)), norm(filt(nz(N), 520, 950, 2))]) * gust ** 2
bed(wind, [(0, 5.55, 0.8), (5.55, 11.05, 1.3), (11.05, 14.85, 0.6), (14.85, 17.6, 1.0), (17.6, 28.25, 0.45), (28.25, 38.6, 0.6), (38.6, 44.65, 0.7), (44.65, 47.65, 1.1), (47.65, DUR, 0.9)], 0.02)
bed(howl, [(5.55, 11.05, 1.0), (44.65, 47.65, 0.8), (47.65, DUR, 0.6)], 0.01)
rumble = np.stack([norm(filt(nz(N), 20, 120)), norm(filt(nz(N), 20, 120))]) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 0.31 * t_all)))
bed(rumble, [(0, 17.6, 1.0), (44.65, DUR, 1.0)], 0.05)
night = np.stack([norm(filt(nz(N), 60, 400)), norm(filt(nz(N), 60, 400))])
bed(night, [(17.6, 28.25, 1.0)], 0.012)

# ================= MIX =================
voice = load('narration.mp3')[:N]; voice = np.pad(voice, (0, N - len(voice)))
hop = 441; fr = N // hop; rms = np.sqrt((voice[:fr * hop].reshape(fr, hop) ** 2).mean(1))
act = np.clip((20 * np.log10(rms + 1e-6) + 42) / 14, 0, 1); env = np.zeros(fr); y = 0
for i, a in enumerate(act): y += (0.5 if a > y else 0.035) * (a - y); env[i] = y
duckv = np.interp(np.arange(N), np.arange(fr) * hop, env)
def level(x):
    m = x if x.ndim == 1 else x.mean(0); a = np.abs(m); return 20 * np.log10(np.sqrt((m[a > 1e-4] ** 2).mean()) + 1e-9)
v_db = level(voice); m_db = level(music); c_db = level(carols)
music_g = 10 ** ((v_db - 14 - m_db) / 20)        # music ~14 dB under the voice in the gaps, ~18 dB under while he speaks
carol_g = 10 ** ((v_db - 9 - c_db) / 20)         # the singing sits closer: ~9 dB under the voice, ~13 dB under while he speaks
mix = np.stack([voice, voice]) * 0.95 + music * music_g * (1 - 0.38 * duckv) + carols * carol_g * (1 - 0.35 * duckv) + fx.y * (1 - 0.2 * duckv) + amb * (1 - 0.25 * duckv)
fo = int(0.8 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  carols {c_db:.1f} (gain {20*np.log10(carol_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
sc = 0.89 / pk
np.savez('stems.npz', music=(music * music_g * (1 - 0.38 * duckv) * sc).astype(np.float32), carols=(carols * carol_g * (1 - 0.35 * duckv) * sc).astype(np.float32), fx=(fx.y * sc).astype(np.float32), amb=(amb * sc).astype(np.float32), voice=(voice * 0.95 * sc).astype(np.float32))
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')

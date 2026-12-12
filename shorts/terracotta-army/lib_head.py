# The farmers who found an underground army (Terracotta Army, 1974) short: original score + sound design + ambience, mixed under the narration.
# Everything is synthesized from scratch with numpy (no samples, no third-party music). Output: mix_raw.wav
import numpy as np, json, subprocess

SR = 44100
DUR = 44.6
N = int(DUR * SR)
rng = np.random.default_rng(1974)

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


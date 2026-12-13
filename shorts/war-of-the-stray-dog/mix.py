# The War of the Stray Dog (1925) short: original score + sound design + ambience, mixed under the narration.
# Everything is synthesized from scratch with numpy (no samples, no third-party music). Output: mix_raw.wav
import numpy as np, json, subprocess

SR = 44100
DUR = 56.0
N = int(DUR * SR)
rng = np.random.default_rng(1925)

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
# ---------------- instruments for this short: a Balkan village band and a small orchestra ----------------
def kaval(f, dur, vel=1.0, vib=0.007, breath=0.28, scoop=0.03):  # end-blown shepherd's flute: soft, breathy, a scoop into each note
    n = int(dur * SR); t = tt(n)
    v = 1 + vib * np.sin(2 * np.pi * 5.4 * t) * np.clip((t - 0.18) / 0.3, 0, 1) - scoop * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f * v) / SR
    x = np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph) + 0.04 * np.sin(4 * ph)
    b = filt(nz(n), f * 0.8, f * 3.5, 2); x = x + breath * b / (np.abs(b).max() + 1e-9) * (0.5 + 0.5 * np.exp(-t * 6))
    return vel * norm(filt(x, 120, 7000, 2)) * seg(n, 0.035, min(0.12, dur * 0.35))
def tamb(f, vel=1.0, dur=0.6):  # tamburica: a bright pick on a pair of steel strings tuned an octave apart
    x = pluck(f, dur, 0.7, 0.991) + 0.45 * pluck(f * 2.003, dur, 0.6, 0.988)
    return vel * norm(filt(x, 120, 7000, 2)) * seg(len(x), 0.001, 0.06)
def reeds(notes, dur, vel=1.0, att=0.08, rel=0.25, bright=2600):  # accordion: two reeds per note, a little apart, so they beat
    n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for nm in notes:
        f = hz(nm) if isinstance(nm, str) else nm
        for det in (-0.0035, 0.0035):
            ph = np.cumsum(f * (1 + det)) / SR; x += np.where((ph % 1) < 0.42, 1.0, -1.0) * 0.6 + (2 * (ph % 1) - 1) * 0.4
    e = np.minimum(1, t / att) * np.minimum(1, np.maximum(0, (dur - t) / rel))
    return vel * norm(filt(x, 110, bright, 2)) * e
def dum(vel=1.0):  # tapan, the big side of the drum (mallet)
    n = int(0.6 * SR); t = tt(n); f = 62 * (1 + 0.6 * np.exp(-t * 30))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) + 0.35 * filt(nz(n), 60, 900) * np.exp(-t * 30)
    return vel * norm(x) * np.minimum(1, t / 0.002)
def tek(vel=1.0):  # tapan, the thin stick on the other skin
    n = int(0.12 * SR); t = tt(n)
    x = filt(nz(n), 1800, 9000) * np.exp(-t * 70) + 0.5 * np.sin(2 * np.pi * 420 * t) * np.exp(-t * 50)
    return vel * norm(x) * np.minimum(1, t / 0.0005)
def brass(notes, dur, vel=1.0, att=0.06, rel=0.3, bright=2600, vib=0.003):  # brass: saw ensemble that opens up on the attack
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
def snare(vel=1.0, dur=0.28):
    n = int(dur * SR); t = tt(n)
    x = filt(nz(n), 1500, 9000) * np.exp(-t * 17) + 0.55 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 30) + 0.3 * np.sin(2 * np.pi * 330 * t) * np.exp(-t * 40)
    return vel * norm(x) * np.minimum(1, t / 0.0006)
def sroll(dur, v0=0.2, v1=1.0, rate=26):
    x = np.zeros(int((dur + 0.3) * SR))
    for k, at in enumerate(np.arange(0, dur, 1 / rate)):
        s = snare(1.0, 0.12) * (v0 + (v1 - v0) * at / dur) * (0.85 + 0.15 * (k % 2)); i = int(at * SR); x[i:i + len(s)] += s
    return x
def bassdrum(vel=1.0):
    n = int(0.5 * SR); t = tt(n); f = 55 * (1 + 0.8 * np.exp(-t * 35))
    return vel * norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) + 0.2 * filt(nz(n), 40, 400) * np.exp(-t * 25))
def cymbal(vel=1.0, dur=2.6):
    n = int(dur * SR); t = tt(n); x = filt(nz(n), 2500, 14000) * np.exp(-t * 1.6)
    x += 0.25 * sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * 2.5) for f in (3120, 4470, 5530, 7210))
    return vel * norm(x) * np.minimum(1, t / 0.002)
def pizz(f, vel=1.0, dur=0.55):
    x = pluck(f, dur, 0.28, 0.986); n = len(x); t = tt(n)
    x = x + 0.25 * np.sin(2 * np.pi * f * t) * np.exp(-t * 9)
    return vel * norm(filt(x, 60, 3500, 2)) * seg(n, 0.001, 0.12)

# ---------------- SFX for this short ----------------
def bark(vel=1.0, f0=430, dur=0.17, seed=0):  # a medium-sized dog's woof: a falling pitched voice through mouth formants
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    f = f0 * (1 + 0.3 * np.exp(-t * 25)) * (1 - 0.3 * t / dur) * (1 + 0.01 * r.standard_normal())
    ph = np.cumsum(f) / SR; src = 2 * (ph % 1) - 1 + 0.25 * filt(r.standard_normal(n), 300, 5000)
    x = filt(src, 450, 950, 2) + 0.7 * filt(src, 1100, 1800, 2) + 0.3 * filt(src, 2300, 3300, 2) + 0.2 * filt(r.standard_normal(n), 1000, 4500) * np.exp(-t * 50)
    return vel * norm(x) * np.minimum(1, t / 0.006) * np.exp(-t * 9) * np.sin(np.pi * np.minimum(1, t / dur)) ** 0.4
def whimper(vel=1.0, dur=0.38):
    n = int(dur * SR); t = tt(n); k = t / dur; f = 950 + 420 * np.sin(np.pi * k * 0.8) - 200 * k
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.015 * np.sin(2 * np.pi * 11 * t))) / SR) + 0.15 * filt(nz(n), 900, 4000)
    return vel * norm(filt(x, 400, 5000)) * np.sin(np.pi * k) ** 1.2
def pant(dur, vel=1.0, rate=4.4, seed=3):  # a dog panting: quick breathy in-outs
    r = np.random.default_rng(seed); n = int(dur * SR); x = np.zeros(n)
    for k, at in enumerate(np.arange(0, dur - 0.1, 1 / rate)):
        m = int(0.1 * SR); tm = tt(m); b = filt(r.standard_normal(m), 900 if k % 2 else 1300, 5200) * np.sin(np.pi * tm / 0.1) ** 2
        i = int(at * SR); x[i:i + m] += b * (0.7 if k % 2 else 1.0)
    return vel * norm(x)
def paw(vel=1.0):  # a padded paw on dry earth
    n = int(0.06 * SR); t = tt(n); return vel * norm(filt(nz(n), 150, 2200) * np.exp(-t * 80) + 0.4 * np.sin(2 * np.pi * 110 * t) * np.exp(-t * 90))
def boot(vel=1.0, crunch=0.5):  # a hobnailed boot on a stony track
    n = int(0.16 * SR); t = tt(n)
    x = filt(nz(n), 90, 1800) * np.exp(-t * 40) + 0.6 * np.sin(2 * np.pi * 75 * t) * np.exp(-t * 55) + crunch * filt(nz(n), 2500, 8000) * np.exp(-t * 70) * (rng.random(n) > 0.6)
    return vel * norm(x) * np.minimum(1, t / 0.002)
def gear(vel=1.0):  # rifle sling and kit jingling on a step
    n = int(0.12 * SR); t = tt(n); x = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * d) for f, d in [(2300, 60), (3400, 80), (4700, 90)]) + 0.5 * filt(nz(n), 1500, 6000) * np.exp(-t * 60)
    return vel * norm(x)
def rifle(vel=1.0, echo=True):  # a rifle shot in a mountain pass: the crack, the report, then the echoes off the slopes
    n = int(2.6 * SR); t = tt(n); x = np.zeros(n)
    crack = filt(nz(n), 1200, 11000) * np.exp(-t * 160) * 1.3
    body = np.sin(2 * np.pi * np.cumsum(110 * (1 + 1.5 * np.exp(-t * 40))) / SR) * np.exp(-t * 13) + 0.8 * filt(nz(n), 150, 2500) * np.exp(-t * 22)
    x += norm(crack + body) * np.minimum(1, t / 0.0004)
    tail = filt(nz(n), 120, 1800) * np.exp(-t * 2.2) * np.minimum(1, t / 0.06); x += 0.12 * norm(tail)
    if echo:
        for d, g, lp in [(0.38, 0.32, 2600), (0.86, 0.2, 1700), (1.45, 0.12, 1100), (1.95, 0.06, 800)]:
            i = int(d * SR); e = filt(x[:n - i], 90, lp); x[i:] += g * e / (np.abs(e).max() + 1e-9)
    return vel * x
def bolt(vel=1.0):  # a straight-pull bolt: back, forward, locked
    x = np.zeros(int(0.32 * SR))
    for at, v, lo, hi in [(0.0, 0.8, 1500, 7000), (0.06, 0.5, 2500, 9000), (0.17, 1.0, 1200, 6000), (0.21, 0.6, 2000, 8000)]:
        c = click(v, 0.014, lo, hi); i = int(at * SR); x[i:i + len(c)] += c
    s = filt(nz(int(0.08 * SR)), 2000, 7000) * 0.25; x[int(0.07 * SR):int(0.07 * SR) + len(s)] += s
    return vel * x
def cloth(dur=0.35, vel=1.0):  # wool tunic rustle
    n = int(dur * SR); t = tt(n); return vel * norm(filt(nz(n), 400, 3500) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 9 * t)))) * np.sin(np.pi * t / dur) ** 1.5
def key_click(vel=1.0, up=False):  # telegraph key and sounder: a brass tick and a woody clack
    n = int(0.06 * SR); t = tt(n); f = 2400 if up else 1500
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 160) + 0.6 * np.sin(2 * np.pi * (f * 1.7) * t) * np.exp(-t * 200) + 0.5 * filt(nz(n), 1500, 8000) * np.exp(-t * 300)
    return vel * norm(x)
def tick(vel=1.0):
    n = int(0.1 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 1600 * t) * np.exp(-t * 90) + 0.4 * filt(nz(n), 2000, 8000) * np.exp(-t * 200))
def scratch(dur, vel=1.0):  # a grease pencil drawing a line on the map
    n = int(dur * SR); t = tt(n); return vel * norm(filt(nz(n), 1500, 7000) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 31 * t)))) * seg(n, 0.03, 0.06)
def lark(vel=1.0, dur=1.6, seed=1):
    r = np.random.default_rng(seed); n = int(dur * SR); x = np.zeros(n); tm = 0.0
    while tm < dur - 0.08:
        m = int(r.uniform(0.025, 0.07) * SR); u = tt(m) / (m / SR); f0 = r.uniform(2600, 5200); f1 = f0 * r.uniform(0.7, 1.4)
        ph = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * u) / SR; i = int(tm * SR)
        if i + m < n: x[i:i + m] += np.sin(ph) * np.sin(np.pi * u) * r.uniform(0.4, 1)
        tm += m / SR + r.uniform(0.01, 0.06)
    return vel * norm(x)

# ================= SCORE: original, D Hijaz (D Eb F# G A Bb C) - kaval, tamburica, accordion, tapan; brass band for the march =================
mus = Bus()
EI = 0.16                                   # eighth note of the 7/8 dance (2+2+3)
CH = {'D': ['D3', 'A3', 'D4', 'F#4'], 'Cm': ['C3', 'G3', 'C4', 'Eb4'], 'Gm': ['G2', 'D3', 'G3', 'Bb3'], 'Eb': ['Eb3', 'Bb3', 'Eb4', 'G4'], 'Bb': ['Bb2', 'F3', 'Bb3', 'D4'],
      'F': ['F2', 'C3', 'F3', 'A3'], 'Dm': ['D3', 'A3', 'D4', 'F4'], 'A': ['A2', 'E3', 'A3', 'C#4'], 'G': ['G2', 'D3', 'G3', 'B3'], 'Dsus': ['D3', 'G3', 'A3', 'D4']}
ROOT = {'D': 'D', 'Cm': 'C', 'Gm': 'G', 'Eb': 'Eb', 'Bb': 'Bb', 'F': 'F', 'Dm': 'D', 'A': 'A', 'G': 'G', 'Dsus': 'D'}
def mel(fn, notes, gain, pan=0.12):
    for at, nm, d in notes: mus.add(fn(hz(nm), d * 1.05), at, gain, pan=pan)
def seven(at, bars, chords, gain=0.1, drum=0.1, tamb_g=0.08, eighth=EI):
    """the 7/8 groove: tapan dum on each group, tek in between, tamburica picking the chord"""
    for b in range(bars):
        c = chords[b % len(chords)]; x0 = at + b * 7 * eighth; notes = CH[c]
        for k in range(7):
            x = x0 + k * eighth; grp = k in (0, 2, 4)
            if drum: mus.add(dum(1.0 if k == 0 else 0.6) if grp else tek(0.55), x, drum * (1.0 if grp else 0.5), pan=-0.05)
            if tamb_g: mus.add(tamb(hz(notes[[0, 2, 1, 3, 2, 1, 3][k]]) * (1 if k else 0.5), 0.9 if grp else 0.6), x, tamb_g, pan=-0.3)
        mus.add(reeds([hz(nm) for nm in notes[1:]], 7 * eighth + 0.05, 1.0, 0.04, 0.12, 2200), x0, gain * 0.45, pan=0.25)
def hit(at, chord, gain=0.15, crash=0.0, timp_root=None):
    mus.add(brass(CH[chord], 1.5, 1.0, 0.03, 0.8, 3000), at, gain)
    if timp_root: mus.add(timp(hz(timp_root), 1.0, 1.8), at, gain * 0.9)
    if crash: mus.add(cymbal(1.0, 2.6), at, crash)

# --- 0-5.0  today, at the border stone: "This dog was the reason two countries almost went to war" ---
mus.add(reeds(['D2', 'A2'], 5.2, 1.0, 0.8, 0.6, 1200), 0.0, 0.05)
for k, x in enumerate(np.arange(0.1, 2.95, EI * 2)): mus.add(tamb(hz(['D3', 'A3', 'F#3', 'A3'][k % 4]), 0.6), x, 0.06, pan=-0.3)
mel(kaval, [(0.32, 'A4', 0.3), (0.64, 'Bb4', 0.16), (0.8, 'A4', 0.16), (0.96, 'G4', 0.3), (1.28, 'F#4', 0.3), (1.6, 'G4', 0.16), (1.76, 'F#4', 0.16), (1.92, 'Eb4', 0.3), (2.24, 'D4', 0.75)], 0.1)
hit(3.18, 'Cm', 0.13, timp_root='C2')                      # "war"
mus.add(strings(['C3', 'G3', 'Eb4'], 1.2, 1.0, 0.05, 0.6, 1600), 3.18, 0.06)
for k, (x, nm) in enumerate([(4.26, 'D3'), (4.42, 'F#3'), (4.58, 'A3'), (4.74, 'D4')]): mus.add(tamb(hz(nm), 0.8), x, 0.075, pan=-0.2)   # "Here's how"
mus.add(rev_cymbal(0.9, 1.0), 4.15, 0.035)
# --- 5.0-7.05  back to 1925: the kaval alone over the drone ---
mus.add(reeds(['D2', 'A2', 'D3'], 2.4, 1.0, 0.25, 0.6, 1500), 5.0, 0.06)
mus.add(strings(['D3', 'A3', 'D4'], 2.4, 1.0, 0.4, 0.7, 1400), 5.0, 0.05)
mel(kaval, [(5.1, 'D5', 0.25), (5.38, 'Eb5', 0.15), (5.55, 'D5', 1.3)], 0.1)
mus.add(bell(hz('D6'), 2.0, 0.6), 5.82, 0.03, pan=0.25)     # "1925"
mel(kaval, [(6.62, 'C5', 0.18), (6.82, 'Bb4', 0.2)], 0.08)
# --- 7.05-11.7  the chase: a 7/8 dance, quick and playful ---
CHASE = ['D', 'Cm', 'D', 'Eb']
seven(7.05, 4, CHASE, 0.1, 0.095, 0.075)
mel(kaval, [(7.05, 'D5', 0.3), (7.37, 'Eb5', 0.16), (7.53, 'F#5', 0.16), (7.69, 'G5', 0.16), (7.85, 'F#5', 0.16), (8.01, 'Eb5', 0.16),
            (8.17, 'D5', 0.3), (8.49, 'C5', 0.16), (8.65, 'Bb4', 0.16), (8.81, 'A4', 0.46),
            (9.29, 'A4', 0.16), (9.45, 'Bb4', 0.16), (9.61, 'C5', 0.16), (9.77, 'D5', 0.16), (9.93, 'Eb5', 0.16), (10.09, 'D5', 0.16), (10.25, 'C5', 0.16),
            (10.41, 'D5', 0.3), (10.73, 'A4', 0.3), (11.05, 'D5', 0.46)], 0.1)
mus.add(dum(1.0), 11.53, 0.1); mus.add(tamb(hz('D3'), 1.0), 11.53, 0.08)
# --- 11.7-17.1  "But the story took a shocking turn": the dance stops; tension, the shout, the shots ---
hit(11.76, 'Cm', 0.11, timp_root='C2')
tr = strings(['D2', 'A2', 'Eb3'], 3.9, 1.0, 0.5, 0.3, 900); tr *= 0.7 + 0.3 * np.sign(np.sin(2 * np.pi * 9 * tt(len(tr)))); mus.add(filt(tr, 40, 1200), 11.85, 0.09)
for x in [12.4, 13.2, 13.9, 14.5, 15.0]: mus.add(dum(0.8), x, 0.08)                           # a heartbeat that quickens
mus.add(dum(0.6), 13.4, 0.05); mus.add(dum(0.6), 14.15, 0.05)
mel(kaval, [(12.66, 'Eb5', 0.45), (13.16, 'D5', 0.35)], 0.07)                               # "shocking turn"
mus.add(brass(['D3', 'Eb3', 'A3'], 0.7, 1.0, 0.02, 0.4, 2400), 14.1, 0.08)                     # the sentry's shout
mus.add(riser(0.75, 1.0, 250, 5000), 14.55, 0.04); mus.add(sroll(0.6, 0.1, 0.8), 14.65, 0.04, pan=0.15)
# the shots: the music drops out; only a low drone is left under the echoes
mus.add(pad(['D1', 'A1'], 2.0, 1.0, 0.4, 1.0), 15.33, 0.09); mus.add(timp(hz('D2'), 1.0, 2.0), 16.52, 0.06)
# --- 17.1-21.4  the map: "much bigger than anyone expected" - the strings swell, a roll into the march ---
mus.add(strings(['D2', 'A2', 'D3', 'F3'], 1.4, 1.0, 0.6, 0.4, 1300), 17.15, 0.09)
mus.add(strings(['Bb1', 'F2', 'Bb2', 'D3'], 1.3, 1.0, 0.3, 0.4, 1500), 18.45, 0.1)
mus.add(strings(['C2', 'G2', 'C3', 'Eb3'], 0.9, 1.0, 0.2, 0.3, 1700), 19.6, 0.1)
mus.add(strings(['D2', 'A2', 'D3', 'F#3'], 1.3, 1.0, 0.1, 0.4, 2000), 20.3, 0.11)
mus.add(brass(['D2', 'A2', 'D3'], 1.2, 1.0, 0.15, 0.5, 1800), 20.3, 0.1); mus.add(timp(hz('D2'), 0.9, 1.4), 20.3, 0.09)
mus.add(sroll(1.0, 0.1, 0.9), 20.45, 0.05, pan=0.15)
# --- 21.4-26.95  the invasion: a brass-band march, in step with the boots ---
QM = np.pi / 5.93                            # one quarter = one step of the column
STEPS = [(np.pi / 2 + k * np.pi) / 5.93 for k in range(int(21.4 * 5.93 / np.pi) - 1, int(27.2 * 5.93 / np.pi) + 1)]
STEPS = [x for x in STEPS if 21.35 <= x <= 26.95]
s0 = STEPS[0]
for k, x in enumerate(STEPS):
    mus.add(bassdrum(0.9 if k % 2 == 0 else 0.6), x, 0.11)
    mus.add(snare(0.55 if k % 2 else 0.35), x + QM / 2, 0.035, pan=0.2)
    if k % 4 == 3: mus.add(snare(0.4), x + QM * 0.75, 0.025, pan=0.2)
    mus.add(brass([hz('D2') if k % 2 == 0 else hz('A1')], QM * 0.8, 1.0, 0.02, 0.15, 1400), x, 0.08)           # tuba on the beat
    mus.add(reeds(['A3', 'D4', 'F#4'] if k < 8 else ['G3', 'C4', 'Eb4'] if k < 10 else ['A3', 'D4', 'F#4'], QM * 0.4, 1.0, 0.01, 0.06, 2400), x + QM / 2, 0.035, pan=0.3)   # accordion off-beats
MARCH = [(0, 'D4', 1), (1, 'D4', 0.5), (1.5, 'Eb4', 0.5), (2, 'F#4', 1), (3, 'G4', 1), (4, 'A4', 1.5), (5.5, 'G4', 0.5), (6, 'F#4', 1), (7, 'Eb4', 1),
         (8, 'D4', 1), (9, 'F#4', 1), (10, 'A4', 1), (11, 'Bb4', 0.5), (11.5, 'A4', 0.5)]
mel(lambda f, d: brass([f, f / 2], d, 1.0, 0.03, 0.12, 2600), [(s0 + b * QM, nm, d * QM) for b, nm, d in MARCH], 0.085, pan=-0.05)
hit(25.94, 'D', 0.13, crash=0.045, timp_root='D2')           # "crisis"
mus.add(strings(CH['D'], 1.1, 1.0, 0.04, 0.6, 2200), 25.94, 0.07)
# --- 26.95-29.7  "But Bulgaria refused to back down" ---
mus.add(reeds(['G2', 'D3', 'G3', 'Bb3'], 2.8, 1.0, 0.3, 0.5, 1500), 26.95, 0.06)
mus.add(strings(['G2', 'D3', 'Bb3'], 2.8, 1.0, 0.5, 0.5, 1200), 26.95, 0.06)
for x, v in [(27.86, 1.0), (28.68, 0.8), (28.84, 1.0)]: mus.add(dum(v), x, 0.11); mus.add(timp(hz('G1'), v, 1.4), x, 0.05)
mel(kaval, [(27.3, 'G4', 0.5), (27.86, 'Bb4', 0.6), (28.68, 'A4', 0.16), (28.84, 'G4', 0.75)], 0.08)
# --- 29.7-33.3  Sofia: the appeal goes out on the wire - a gentle, hopeful line ---
for k, x in enumerate(np.arange(29.8, 33.2, EI * 2)):
    c = 'Gm' if x < 30.75 else 'Eb' if x < 31.18 else 'Bb' if x < 32.1 else 'F'
    mus.add(pizz(hz(CH[c][[0, 2, 1, 2][k % 4]]), 0.7), x, 0.06, pan=-0.3)
mus.add(strings(CH['Gm'], 1.1, 1.0, 0.4, 0.4, 1300), 29.8, 0.05); mus.add(strings(CH['Eb'], 0.5, 1.0, 0.2, 0.3, 1300), 30.75, 0.05)
mus.add(strings(CH['Bb'], 1.0, 1.0, 0.2, 0.4, 1500), 31.18, 0.06); mus.add(strings(CH['F'], 1.25, 1.0, 0.2, 0.4, 1600), 32.1, 0.06)
mel(kaval, [(30.46, 'G4', 0.3), (30.82, 'A4', 0.3), (31.18, 'Bb4', 0.3), (31.5, 'C5', 0.5), (32.1, 'D5', 0.35), (32.5, 'C5', 0.3), (32.88, 'A4', 0.4)], 0.085)
# --- 33.3-35.65  Paris: the Council orders a withdrawal - formal, then resolved in D major ---
mus.add(strings(CH['Bb'], 0.75, 1.0, 0.1, 0.3, 1600), 33.38, 0.08); mus.add(brass(CH['Bb'], 0.7, 1.0, 0.05, 0.3, 2000), 33.38, 0.06)
mus.add(strings(CH['F'], 0.5, 1.0, 0.05, 0.25, 1600), 34.02, 0.08); mus.add(timp(hz('F2'), 0.8, 1.0), 34.26, 0.07)
mus.add(strings(CH['Gm'], 0.45, 1.0, 0.05, 0.25, 1600), 34.7, 0.08)
mus.add(strings(['A2', 'E3', 'A3', 'C#4'], 0.35, 1.0, 0.05, 0.2, 1700), 34.96, 0.07)
mus.add(strings(['D3', 'A3', 'D4', 'F#4', 'A4'], 1.6, 1.0, 0.05, 1.0, 2200), 35.1, 0.1); mus.add(brass(['D3', 'A3', 'D4', 'F#4'], 1.3, 1.0, 0.05, 0.8, 2400), 35.1, 0.08)
mus.add(bell(hz('D6'), 2.2, 0.7), 35.1, 0.04, pan=0.2); mus.add(bell(hz('A5'), 2.0, 0.5), 35.25, 0.025, pan=-0.2)
# --- 35.65-37.3  home: the march again, in D major, quiet and receding ---
WSTEPS = [(np.pi / 2 + k * np.pi - 0.4) / 5.2 for k in range(int(35.5 * 5.2 / np.pi), int(37.6 * 5.2 / np.pi) + 1)]
WSTEPS = [x for x in WSTEPS if 35.65 <= x <= 37.3]
for k, x in enumerate(WSTEPS): mus.add(bassdrum(0.5), x, 0.05); mus.add(snare(0.3), x + np.pi / 5.2 / 2, 0.015, pan=0.2)
mel(lambda f, d: brass([f], d, 1.0, 0.05, 0.2, 1800), [(35.75, 'D4', 0.3), (36.06, 'F#4', 0.3), (36.37, 'A4', 0.45), (36.86, 'F#4', 0.4)], 0.06)
mus.add(strings(CH['D'], 1.8, 1.0, 0.3, 0.7, 1500), 35.7, 0.05)
# --- 37.3-43.35  the archives: "the crazy part" - a curious, tiptoeing tune ---
for k, x in enumerate(np.arange(37.4, 43.2, EI * 2)):
    c = 'D' if x < 38.9 else 'Cm' if x < 40.4 else 'D' if x < 41.9 else 'Eb'
    mus.add(pizz(hz(CH[c][[0, 2, 1, 3][k % 4]]), 0.6 + 0.3 * (k % 4 == 0)), x, 0.055, pan=-0.3)
mel(kaval, [(38.32, 'A5', 0.08), (38.4, 'Bb5', 0.08), (38.48, 'A5', 0.08), (38.56, 'Bb5', 0.08), (38.64, 'A5', 0.3)], 0.06)   # "crazy": a trill
mel(kaval, [(40.46, 'G4', 0.25), (40.74, 'A4', 0.25), (41.02, 'G4', 0.25)], 0.07)                    # "debate": back and forth
mus.add(kaval(hz('D5'), 0.5, 1.0, 0.01, 0.3, 0.12), 41.4, 0.075, pan=0.1)                       # "dog": a little whoop
mus.add(strings(['D3', 'A3', 'D4'], 5.8, 1.0, 1.0, 0.8, 1100), 37.4, 0.04)
hit(43.42, 'D', 0.1, timp_root='D2')                         # "But one thing is certain"
# --- 43.35-56  today: the theme comes home, warm, in D; the end card ---
mus.add(reeds(['D2', 'A2'], 12.7, 1.0, 1.0, 2.5, 1300), 43.4, 0.05)
for a, c, d in [(43.45, 'D', 2.6), (46.05, 'G', 1.8), (47.85, 'Cm', 1.2), (49.05, 'D', 1.6), (50.65, 'Bb', 1.15), (51.8, 'A', 1.6), (53.45, 'D', 2.55)]:
    mus.add(strings(CH[c], d + 0.4, 1.0, 0.5, 0.6, 1500), a, 0.06)
seven(45.06, 6, ['D', 'D', 'G', 'Cm', 'D', 'A'], 0.07, 0.05, 0.055)
mel(kaval, [(45.1, 'A4', 0.6), (45.72, 'D5', 0.35), (46.1, 'F#5', 0.6), (46.86, 'E5', 0.4), (47.32, 'D5', 0.3), (47.62, 'Eb5', 0.25), (47.9, 'D5', 0.25), (48.2, 'C5', 0.55),
            (48.78, 'D5', 0.3), (49.1, 'A4', 0.75), (49.92, 'Bb4', 0.3), (50.24, 'C5', 0.3), (50.84, 'D5', 0.4), (51.28, 'Eb5', 0.3)], 0.085)
for k, x in enumerate(np.arange(51.8, 52.6, 0.08)): mus.add(tamb(hz(['D4', 'F#4', 'A4', 'D5', 'Eb5', 'F#5', 'A5', 'C6', 'D6', 'F#6'][k % 10]), 0.6), x, 0.05, pan=0.2 * (k % 2 * 2 - 1))  # "spiral out of control"
mus.add(riser(0.8, 1.0, 400, 6000), 51.8, 0.03)
hit(52.6, 'D', 0.08)
mus.add(strings(['D3', 'A3', 'D4', 'F#4', 'A4'], 3.0, 1.0, 0.4, 2.2, 1800), 53.45, 0.08)
mel(kaval, [(53.5, 'F#5', 0.35), (53.88, 'E5', 0.2), (54.1, 'D5', 1.8)], 0.085)
mus.add(bell(hz('D6'), 2.4, 0.6), 53.5, 0.035, pan=0.2); mus.add(dum(0.8), 53.45, 0.07); mus.add(timp(hz('D2'), 0.6, 2.0), 53.45, 0.06)
music = reverb(mus.y, 2.2, 0.25, seed=5)

# ================= SOUND EFFECTS (synced to the picture) =================
fx = Bus()
# 1. hook: the dog pants beside him, then one happy woof
p = pant(4.6, 1.0, 4.4); p *= env_pts([(0, 1), (0.4, 1), (0.6, 0.25), (3.0, 0.25), (3.2, 1), (4.6, 1)], len(p)); fx.add(p, 0.0, 0.008, pan=-0.35)
fx.add(bark(1.0, 440, 0.17, 1), 4.77, 0.12, pan=-0.35)
FL0 = 15.3
# 3. the chase: the dog's paws, the soldier's boots and his kit (the camera tracks them, so the levels hold steady)
for k in range(int(7.05 * 15.5 / (2 * np.pi)), int(15.6 * 15.5 / (2 * np.pi)) + 1):
    for off in (np.pi / 2, np.pi / 2 + 0.9 * np.pi):
        x = (off + 2 * np.pi * k) / 15.5
        if 7.05 <= x < FL0:
            for j in (0, 0.028): fx.add(paw(0.8 + 0.2 * rng.random()), x + j, 0.04 if x < 11.7 else 0.022, pan=0.1)
for k in range(int(7.05 * 9.6 / np.pi), int(15.6 * 9.6 / np.pi) + 1):
    x = (np.pi / 2 + k * np.pi) / 9.6
    if 7.05 <= x < FL0:
        sl = 1 - 0.5 * min(1, max(0, (x - 14.2) / 1.1)); fx.add(boot(0.9 * sl), x, (0.055 if x < 11.7 else 0.028) * sl, pan=-0.1); fx.add(gear(0.7), x + 0.01, (0.014 if x < 11.7 else 0.007) * sl, pan=-0.1)
p = pant(4.6, 1.0, 5.5, 7); fx.add(p, 7.05, 0.006, pan=0.1)
# 4. the shots: the rifle comes up, two shots, the echoes, a bolt between them; the birds burst out of the trees; a whimper
fx.add(cloth(0.4, 1.0), 13.45, 0.02, pan=0.2); fx.add(click(0.6, 0.012, 1500, 7000), 13.8, 0.015, pan=0.2)
fx.add(cloth(0.5, 1.0), 14.6, 0.03, pan=0.15); fx.add(click(0.8, 0.014, 1200, 6000), 15.13, 0.03, pan=0.15)   # shouldered
FL = [15.3, 16.5]                                                                   # FLASHES in overlay.js
fx.add(rifle(1.0), FL[0], 0.32, pan=0.0); fx.add(bolt(1.0), 15.95, 0.035, pan=-0.35); fx.add(rifle(0.92), FL[1], 0.3, pan=-0.35)
fx.add(cloth(0.35, 1.0), FL[0] + 0.03, 0.03, pan=0.3)                                    # the soldier throws himself down
for k in range(5): fx.add(flap(0.7, 1.0, 34 + 5 * k), FL[0] + 0.08 + k * 0.09, 0.012, pan=-0.6 + 0.25 * k)
fx.add(whimper(1.0, 0.38), FL[0] + 0.2, 0.03, pan=0.2)
for k in range(3):                        # the run back: dogRun phase is (t - FL[0] - 0.5) * 15.5
    for off in (np.pi / 2, np.pi / 2 + 0.9 * np.pi):
        x = FL[0] + 0.5 + (off + 2 * np.pi * k) / 15.5
        if FL[0] + 0.55 <= x < FL[0] + 1.1: fx.add(paw(0.8), x, 0.02, pan=0.15); fx.add(paw(0.6), x + 0.03, 0.016, pan=0.15)
# 5. the map: the grease pencil draws the advance
fx.add(scratch(1.2, 1.0), 20.0, 0.018, pan=0.1)
# 6. the march: boots in step on the stony track, kit jingling, the officer out in front
for k, x in enumerate(STEPS):
    for j in range(6): fx.add(boot(0.8 + 0.2 * rng.random(), 0.6), x + rng.uniform(-0.018, 0.018), 0.03, pan=rng.uniform(-0.5, 0.5))
    fx.add(gear(0.8), x + 0.015, 0.016, pan=rng.uniform(-0.3, 0.3))
# 7. Petrich: the town square holds its breath (in the ambience); the sergeant steps up to the wall
fx.add(boot(0.7, 0.2), 27.55, 0.014, pan=-0.1); fx.add(boot(0.6, 0.2), 27.95, 0.012, pan=-0.1)
# 8. Sofia: the operator keys the appeal (each dot and dash, key down and up)
MORSE = [0, 0.12, 0.3, 0.38, 0.62, 0.7, 0.78, 1.02, 1.3, 1.38, 1.56, 1.74, 1.82, 2.1, 2.18, 2.42, 2.66, 2.74, 2.98, 3.06]
for c in range(2):
    for i, m in enumerate(MORSE):
        x = 29.9 + c * 3.3 + m; dd = 0.16 if i % 3 == 1 else 0.06
        if x + dd < 33.3: fx.add(key_click(1.0), x, 0.042, pan=0.25); fx.add(key_click(0.7, True), x + dd, 0.03, pan=0.25)
fx.add(paper(0.6, 0.3), 29.85, 0.014, pan=-0.3)
# 9. Paris: the chairman's page
fx.add(paper(0.7, 0.35), 33.45, 0.016)
# 10. the withdrawal: boots on the track, fewer and softer
for x in WSTEPS:
    for j in range(4): fx.add(boot(0.7, 0.5), x + rng.uniform(-0.02, 0.02), 0.02, pan=rng.uniform(-0.4, 0.4))
# 11. the archives: the front page laid on the table; the dog's head tilt and a questioning woof
fx.add(paper(0.8, 0.5), 39.5, 0.02, pan=0.0); fx.add(paper(0.5, 0.25), 40.25, 0.014)
fx.add(whimper(0.8, 0.3), 41.75, 0.012, pan=0.35); fx.add(bark(1.0, 520, 0.15, 3), 42.4, 0.09, pan=0.35)
p = pant(2.2, 1.0, 4.4, 9); fx.add(p, 37.3, 0.005, pan=0.35); p = pant(0.9, 1.0, 4.4, 10); fx.add(p, 42.6, 0.005, pan=0.35)
# 12. today: his steps and the dog's trot, they stop; two woofs while he waves goodbye
for k in range(0, 40):
    x = 43.35 + (np.pi / 2 + k * np.pi) / 5.4
    if x < 49.85: fx.add(footstep(0.7, soft=False), x, 0.035 * (1 if x < 49.0 else max(0.2, 1 - (x - 49.0) / 0.9)), pan=0.05)
for k in range(0, 120):
    x = 43.35 + (np.pi / 2 + k * np.pi) / 10.5
    if x < 49.85: fx.add(paw(0.7), x, 0.02, pan=-0.2); fx.add(paw(0.5), x + 0.02, 0.015, pan=-0.2)
p = pant(10.0, 1.0, 4.4, 11); fx.add(p, 43.35, 0.005, pan=-0.2)
fx.add(bark(1.0, 470, 0.15, 5), 54.2, 0.09, pan=-0.2); fx.add(bark(0.9, 500, 0.14, 6), 54.45, 0.08, pan=-0.2)
fx.add(cloth(0.4, 0.8), 53.55, 0.01)
# overlay graphics
EV = json.load(open('events.json'))
for e in EV:
    k, at = e['kind'], e['t']
    if k == 'title': fx.add(paper(0.6, 0.35), at, 0.01, pan=0.1)
    elif k == 'hdr': fx.add(whoosh(0.35, 0.8), at - 0.18, 0.01)
    elif k == 'roll': fx.add(whoosh(e['dur'] + 0.3, 1.0), at - 0.1, 0.013)
    elif k == 'tick': fx.add(tick(0.35 if e.get('soft') else 0.6), at, 0.009 if e.get('soft') else 0.015, pan=-0.4)
    elif k == 'chip': fx.add(paper(0.6, 0.25), at, 0.008)
    elif k == 'pin': fx.add(click(0.6, 0.015, 1500, 7000), at, 0.012); fx.add(bell(hz('A6'), 0.8, 0.5), at + 0.3, 0.006)
    elif k == 'end': fx.add(paper(0.7, 0.4), at - 0.1, 0.014)
fx.y = reverb(fx.y, 1.2, 0.1, seed=7)

# ================= AMBIENCE (per scene, crossfaded at the cuts) =================
amb = np.zeros((2, N)); t_all = tt(N); F = 0.3
def span_env(a, b, v=1.0):
    p = [(a, v)] if a <= 0 else [(a, 0), (a + F, v)]
    p += [(b, v), (b + F, 0)] if b < DUR else [(DUR, v)]
    return env_pts(p)
def bed(x_st, spans, gain): amb[:] += x_st * sum(span_env(*sp) for sp in spans) * gain
wind = np.stack([norm(filt(nz(N), 120, 2200)), norm(filt(nz(N), 120, 2200))]) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * t_all) * np.sin(2 * np.pi * 0.05 * t_all + 1))
bed(wind, [(0, 17.1, 1.0), (21.4, 26.95, 0.9), (35.65, 37.3, 0.8), (43.35, DUR, 1.0)], 0.022)
leaves = np.stack([rustle(DUR, 1.0, 40, 2500, 9000, 21), rustle(DUR, 1.0, 40, 2500, 9000, 22)])
bed(leaves, [(0, 15.5, 1.0), (21.4, 26.95, 0.7), (43.35, DUR, 1.0)], 0.006)
birds = np.zeros((2, N))
for k, x in enumerate(list(np.arange(0.4, 15.0, 1.7)) + list(np.arange(43.5, DUR - 1.5, 1.5))):
    l = lark(1.0, 1.1, 300 + k); i = int(x * SR); birds[:, i:i + len(l)] += pan_st(l, -0.5 if k % 2 else 0.45)
bed(birds, [(0, 15.25, 1.0), (43.35, DUR, 1.0)], 0.007)
dusk = np.stack([crickets(DUR, 1.0, 4, 4300), crickets(DUR, 1.0, 5, 4700)])
bed(dusk, [(35.65, 37.3, 1.0)], 0.005)
room = np.stack([norm(filt(nz(N), 40, 420)), norm(filt(nz(N), 40, 420))])
bed(room, [(17.1, 21.4, 0.8), (29.7, 33.3, 0.9), (33.3, 35.65, 1.3), (37.3, 43.35, 0.9)], 0.02)
clock = np.zeros((2, N))
for x in np.arange(0.15, DUR, 1.0):
    c = tick(0.5 if int(x) % 2 else 0.4); i = int(x * SR); clock[:, i:i + len(c)] += pan_st(filt(c, 600, 6000), 0.45)
bed(clock, [(29.7, 33.3, 1.0), (37.3, 43.35, 0.8)], 0.008)
town = np.stack([murmur(DUR, 1.0, 31, 6), murmur(DUR, 1.0, 32, 6)])
bed(town, [(26.95, 29.7, 1.0)], 0.012)
council = np.stack([murmur(DUR, 1.0, 41, 8), murmur(DUR, 1.0, 42, 8)])
bed(council, [(33.3, 35.65, 1.0)], 0.006)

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
fo = int(0.8 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
sc = 0.89 / pk
np.savez('stems.npz', music=(music * music_g * (1 - 0.38 * duckv) * sc).astype(np.float32), fx=(fx.y * sc).astype(np.float32), amb=(amb * sc).astype(np.float32), voice=(voice * 0.95 * sc).astype(np.float32))
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')

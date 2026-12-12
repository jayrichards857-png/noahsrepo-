# Spain's ghost airport (Ciudad Real) short: original score + sound design + ambience, mixed under the narration.
# Everything is synthesized from scratch with numpy (no samples, no third-party music). Output: mix_raw.wav
import numpy as np, json, subprocess

SR = 44100
DUR = 47.0
N = int(DUR * SR)
rng = np.random.default_rng(2008)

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


# ---------------- extra instruments and SFX for this short ----------------
def gtr(f, dur=2.4, bright=0.45, decay=0.9965, vel=1.0):
    """nylon-string guitar: Karplus-Strong string plus a little body resonance"""
    x = pluck(f, dur, bright, decay)
    n = len(x); t = tt(n)
    body = np.convolve(x, (np.sin(2 * np.pi * 105 * t[:2048]) * np.exp(-t[:2048] * 60)) * 0.02, 'full')[:n]
    return vel * norm(filt(x + body, 70, 6500, 2))
def strum(bus, notes, at, gain, spread=0.016, up=False, dur=2.4, bright=0.45, pan=0.0, vel=1.0):
    ns = notes[::-1] if up else notes
    for i, nm in enumerate(ns):
        bus.add(gtr(hz(nm), dur, bright, vel=vel * (0.85 + 0.15 * (i == 0))), at + i * spread, gain / np.sqrt(len(ns)) * 1.6, pan=pan + 0.06 * (i - len(ns) / 2) / len(ns))
def shaker(vel=1.0, dur=0.06):
    n = int(dur * SR); t = tt(n); return vel * norm(filt(nz(n), 4000, 12000)) * np.sin(np.pi * t / dur) ** 2
def metal_clank(vel=1.0, f=1300, dur=0.5):
    n = int(dur * SR); t = tt(n)
    x = sum(a * np.sin(2 * np.pi * f * m * t + rng.uniform(0, 6)) * np.exp(-t * d) for m, a, d in [(1, 1, 18), (1.47, 0.6, 22), (2.09, 0.45, 28), (2.76, 0.3, 35), (3.9, 0.2, 45)])
    x += 0.6 * filt(nz(n), 1500, 8000) * np.exp(-t * 120)
    return vel * norm(x)
def engine(dur, f0=26, vel=1.0, lp=500):  # diesel idle/run: firing pulses + rumble
    n = int(dur * SR); t = tt(n); ph = 2 * np.pi * f0 * t
    x = np.sign(np.sin(ph)) * 0.3 + np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.6 * filt(nz(n), 40, 300)
    return vel * norm(filt(x, 30, lp, 2))
def motor(dur, f=95, vel=1.0):  # crane slew motor whine
    n = int(dur * SR); t = tt(n); ph = 2 * np.pi * np.cumsum(f * (1 + 0.02 * np.sin(2 * np.pi * 0.7 * t))) / SR
    return vel * norm(filt(2 * ((ph / (2 * np.pi)) % 1) - 1, 60, 1200, 2) + 0.3 * filt(nz(n), 200, 2000))
def footstep(vel=1.0, hard=True):
    n = int(0.11 * SR); t = tt(n)
    x = filt(nz(n), 150, 3200 if hard else 1800) * np.exp(-t * 55) + 0.6 * np.sin(2 * np.pi * 90 * t) * np.exp(-t * 70)
    return vel * norm(x) * np.minimum(1, t / 0.001)
def wheels(dur, vel=1.0, joint=0.42):  # roller suitcase on tiles: rolling rumble + joint clicks
    n = int(dur * SR); t = tt(n); x = 0.6 * norm(filt(nz(n), 180, 1600))
    for j in np.arange(rng.uniform(0, joint), dur - 0.02, joint):
        c = click(rng.uniform(0.5, 1), 0.012, 600, 4000); i = int(j * SR); x[i:i + len(c)] += c
    return vel * x * seg(n, 0.15, 0.2)
def clap1(vel=1.0):
    n = int(0.03 * SR); t = tt(n); lo = rng.uniform(700, 1400)
    return vel * norm(filt(nz(n), lo, lo * 4)) * np.exp(-t * rng.uniform(110, 180))
def applause(dur, vel=1.0, people=14, rate=4.2, seed=3):
    r = np.random.default_rng(seed); n = int(dur * SR); st = np.zeros((2, n))
    for p in range(people):
        pn = r.uniform(-0.8, 0.8); per = 1 / (rate * r.uniform(0.8, 1.25)); x0 = r.uniform(0, per)
        for tm in np.arange(x0, dur - 0.05, per):
            c = clap1(r.uniform(0.5, 1)); i = int((tm + r.normal(0, 0.008)) * SR)
            if 0 <= i < n - len(c): st[:, i:i + len(c)] += pan_st(c, pn)
    return vel * st / (np.abs(st).max() + 1e-9)
def cheer(dur, vel=1.0, seed=4):  # crowd "hey!" swell: voiced band noise with vowel-like formants
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for v in range(10):
        f0 = r.uniform(170, 330) * (1 + 0.08 * np.sin(2 * np.pi * r.uniform(0.5, 1.5) * t))
        ph = 2 * np.pi * np.cumsum(f0) / SR; src = sum(np.sin(k * ph) / k for k in range(1, 12))
        x += filt(src, 500, 900, 2) + 0.6 * filt(src, 1000, 1500, 2)
    x += 0.5 * filt(nz(n), 400, 3000)
    return vel * norm(x) * np.minimum(1, t / 0.15) * np.exp(-t * 1.4)
def snip(vel=1.0):
    n = int(0.12 * SR); t = tt(n); x = np.zeros(n)
    for d, a in [(0, 0.6), (0.035, 1.0)]:
        i = int(d * SR); m = n - i; tm = tt(m)
        x[i:] += a * (filt(nz(m), 3000, 12000) * np.exp(-tm * 220) + 0.25 * np.sin(2 * np.pi * 4300 * tm) * np.exp(-tm * 60))
    return vel * norm(x)
def pop(vel=1.0):  # confetti cannon
    n = int(0.5 * SR); t = tt(n)
    x = np.sin(2 * np.pi * np.cumsum(140 * np.exp(-t * 8) + 50) / SR) * np.exp(-t * 14) + 0.8 * filt(nz(n), 300, 6000) * np.exp(-t * 30)
    return vel * norm(x) * np.minimum(1, t / 0.001)
def rustle(dur, vel=1.0, rate=90, lo=2500, hi=10000, seed=6):  # light paper / confetti / dry grass rustle
    r = np.random.default_rng(seed); n = int(dur * SR); x = 0.25 * filt(r.standard_normal(n), lo, hi)
    g = int(0.01 * SR)
    for _ in range(int(rate * dur)):
        i = r.integers(0, n - g); x[i:i + g] += r.uniform(0.2, 1) * filt(r.standard_normal(g), lo, hi) * np.exp(-tt(g) * 400)
    return vel * norm(x)
def flutter(dur, vel=1.0, rate=11, seed=8):  # flag fabric in the wind
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    am = 0.5 + 0.5 * np.sin(2 * np.pi * rate * t + 2 * np.sin(2 * np.pi * 0.6 * t)) ** 2
    return vel * norm(filt(r.standard_normal(n), 250, 3500) * am)
def lark(vel=1.0, dur=1.6, seed=1):  # rapid, varied skylark-like song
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
def chain_rattle(dur, vel=1.0, rate=34, seed=10):
    r = np.random.default_rng(seed); n = int(dur * SR); x = np.zeros(n)
    for _ in range(int(rate * dur)):
        m = int(0.08 * SR); tm = tt(m); f = r.uniform(2500, 5500)
        c = (np.sin(2 * np.pi * f * tm) + 0.5 * np.sin(2 * np.pi * f * 1.53 * tm)) * np.exp(-tm * r.uniform(60, 120)) + 0.5 * filt(nz(m), 3000, 10000) * np.exp(-tm * 300)
        i = r.integers(0, n - m); x[i:i + m] += c * r.uniform(0.3, 1)
    return vel * norm(x) * seg(n, 0.05, 0.1)
def lock_click(vel=1.0):
    n = int(0.25 * SR); t = tt(n)
    x = filt(nz(n), 1500, 9000) * np.exp(-t * 300) + 0.4 * np.sin(2 * np.pi * 3100 * t) * np.exp(-t * 40) + 0.3 * np.sin(2 * np.pi * 180 * t) * np.exp(-t * 60)
    y = np.zeros(n); d = int(0.03 * SR); y[d:] = 0.6 * x[:-d]
    return vel * norm(x + y)
def clunk(vel=1.0):  # big breaker switching off
    n = int(0.7 * SR); t = tt(n)
    x = np.sin(2 * np.pi * np.cumsum(75 * (1 + 0.6 * np.exp(-t * 30))) / SR) * np.exp(-t * 9) + 0.7 * filt(nz(n), 300, 4000) * np.exp(-t * 80) + 0.4 * filt(nz(n), 60, 300) * np.exp(-t * 12)
    return vel * norm(x) * np.minimum(1, t / 0.001)
def creak(dur=0.6, vel=1.0, f=140):  # door / sign creak: stick-slip friction
    n = int(dur * SR); t = tt(n); fr = f * (1 + 0.35 * np.sin(np.pi * t / dur)) * (1 + 0.05 * nz(n).cumsum() / np.sqrt(n))
    ph = np.cumsum(fr) / SR; x = (ph % 1) ** 6
    return vel * norm(filt(x - x.mean(), 300, 2500, 2)) * np.sin(np.pi * t / dur)
def gavel_hit(vel=1.0):
    n = int(0.6 * SR); t = tt(n)
    x = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) + 0.7 * np.sin(2 * np.pi * 560 * t) * np.exp(-t * 45) + 0.35 * np.sin(2 * np.pi * 1330 * t) * np.exp(-t * 70)
    x += 1.2 * filt(nz(n), 900, 6000) * np.exp(-t * 260) + 0.5 * filt(nz(n), 60, 250) * np.exp(-t * 25)
    return vel * norm(x) * np.minimum(1, t / 0.0005)
def stamp_thud(vel=1.0):
    n = int(0.35 * SR); t = tt(n)
    x = np.sin(2 * np.pi * np.cumsum(110 * (1 + np.exp(-t * 40))) / SR) * np.exp(-t * 22) + 0.8 * filt(nz(n), 400, 5000) * np.exp(-t * 90)
    return vel * norm(x)
def tick_clock(vel=1.0):
    return click(vel, 0.01, 2500, 7000) + 0.5 * np.pad(click(vel, 0.008, 1200, 4000), (int(0.006 * SR), 0))[:int(0.01 * SR)]
def flapclack(vel=1.0):  # one split-flap leaf landing
    n = int(0.02 * SR); t = tt(n)
    x = filt(nz(n), rng.uniform(1100, 1600), 7000) * np.exp(-t * rng.uniform(380, 520)) + 0.3 * np.sin(2 * np.pi * rng.uniform(700, 900) * t) * np.exp(-t * 250)
    return vel * norm(x)
def breath(dur=0.8, vel=1.0):  # a soft yawn-like exhale
    n = int(dur * SR); t = tt(n); k = t / dur
    x = filt(nz(n), 350, 1700, 2) + 0.6 * filt(nz(n), 900, 2600, 2) * (1 - k)
    return vel * norm(x) * np.sin(np.pi * k) ** 1.5 * (1 - 0.5 * k)
def step_times(t0, t1, dist, stride):
    res, nxt = [], stride * 0.5
    for k in np.linspace(0, 1, 2000):
        s = dist * (k * k / 0.3 if k < 0.15 else 1 - (1 - k) ** 2 / 0.3 if k > 0.85 else (k - 0.075) / 0.85)
        if s >= nxt: res.append(t0 + k * (t1 - t0)); nxt += stride
    return res

# ================= SCORE: original nylon guitar, strings and percussion (A minor / Andalusian colour) =================
mus = Bus()
CH = {'Am': ['A2', 'E3', 'A3', 'C4', 'E4'], 'G': ['G2', 'B2', 'D3', 'G3', 'B3', 'G4'], 'F': ['F2', 'C3', 'F3', 'A3', 'C4', 'F4'], 'E': ['E2', 'B2', 'E3', 'G#3', 'B3', 'E4'],
      'C': ['C3', 'E3', 'G3', 'C4', 'E4'], 'Dm': ['D3', 'A3', 'D4', 'F4'], 'G/B': ['B2', 'D3', 'G3', 'B3', 'G4'], 'E7': ['E2', 'B2', 'D3', 'G#3', 'B3', 'E4']}
STR = {'Am': ['A2', 'E3', 'A3', 'C4'], 'G': ['G2', 'D3', 'G3', 'B3'], 'F': ['F2', 'C3', 'F3', 'A3'], 'E': ['E2', 'B2', 'E3', 'G#3'], 'C': ['C3', 'G3', 'C4', 'E4'], 'Dm': ['D3', 'A3', 'D4', 'F4'], 'G/B': ['B2', 'D3', 'G3', 'B3']}
ARPG = {'Am': ['A2', 'E3', 'A3', 'C4', 'E4', 'C4', 'A3', 'E3'], 'F': ['F2', 'C3', 'F3', 'A3', 'C4', 'A3', 'F3', 'C3'], 'G': ['G2', 'D3', 'G3', 'B3', 'D4', 'B3', 'G3', 'D3'],
        'E': ['E2', 'B2', 'E3', 'G#3', 'B3', 'G#3', 'E3', 'B2'], 'Dm': ['D3', 'A3', 'D4', 'F4', 'A4', 'F4', 'D4', 'A3'], 'C': ['C3', 'G3', 'C4', 'E4', 'G4', 'E4', 'C4', 'G3']}
E8 = 0.3125  # eighth note at 96 bpm
def arp(at, end, chord, gain, step=E8, bright=0.4, pan=-0.15):
    for k, x in enumerate(np.arange(at, end - 0.04, step)):
        mus.add(gtr(hz(ARPG[chord][k % 8]), 1.8, bright, vel=0.75 + 0.25 * (k % 4 == 0)), x, gain, pan=pan)
# --- 0-3.0  they built it: gentle, curious guitar, growing ---
mus.add(pad(['A2', 'E3', 'B3'], 3.4, 1.0, 1.0, 0.6), 0.0, 0.22)
arp(0.05, 1.32, 'Am', 0.30); arp(1.32, 2.36, 'F', 0.32); arp(2.36, 3.0, 'G', 0.34)
mus.add(timp(hz('F2'), 0.8, 1.6), 1.32, 0.3); mus.add(strings(STR['F'], 1.3, 1.0, 0.3, 0.5, 1500), 1.32, 0.16)
mus.add(strings(STR['G'], 0.9, 1.0, 0.2, 0.3, 1700), 2.36, 0.19); mus.add(riser(0.9, 1.0, 400, 5000), 2.15, 0.08)
# --- 3.0-6.15  the plan: hopeful, full strums and strings ---
DREAM = [(3.0, 'C'), (3.78, 'G/B'), (4.56, 'Am'), (5.34, 'F')]
for i, (at, c) in enumerate(DREAM):
    end = DREAM[i + 1][0] if i + 1 < len(DREAM) else 6.12
    mus.add(strings(STR[c], end - at + 0.25, 1.0, 0.15, 0.25, 2000), at, 0.22)
    for j, x in enumerate(np.arange(at, end - 0.05, E8 * 2)):  # down, down-up pattern
        strum(mus, CH[c], x, 0.26 if j == 0 else 0.18, up=False, dur=1.2, bright=0.55)
        strum(mus, CH[c][2:], x + E8, 0.12, up=True, dur=0.8, bright=0.55)
for x in np.arange(3.0, 6.1, E8 / 2): mus.add(shaker(0.6 + 0.4 * (round(x / (E8 / 2)) % 2 == 0)), x, 0.035, pan=0.35)
for at, nm in [(3.05, 'E5'), (3.4, 'G5'), (3.78, 'D5'), (4.14, 'G5'), (4.56, 'C5'), (4.95, 'E5'), (5.34, 'A4'), (5.72, 'C5')]:
    mus.add(piano(hz(nm), 1.6, 0.45), at, 0.24, pan=0.15)
mus.add(timp(hz('C2') * 2, 0.7, 1.2), 3.0, 0.22); mus.add(rev_cymbal(0.9, 1.0), 5.25, 0.06)
# --- 6.15-8.45  nobody came: the band stops, one lonely guitar ---
mus.add(piano(hz('A1'), 3.5, 0.6), 6.18, 0.3); mus.add(pad(['A2', 'E3'], 2.4, 1.0, 0.4, 0.8), 6.2, 0.12)
for at, nm in [(6.75, 'E4'), (7.35, 'C4'), (7.95, 'B3')]: mus.add(gtr(hz(nm), 2.2, 0.3, vel=0.7), at, 0.26, pan=0.1)
# --- 8.45-14.1  December 2008: the opening, bright and ceremonial ---
OPEN = [(8.45, 'F'), (9.52, 'G'), (10.38, 'C'), (11.24, 'C'), (12.18, 'Am'), (13.02, 'F')]
for i, (at, c) in enumerate(OPEN):
    end = OPEN[i + 1][0] if i + 1 < len(OPEN) else 14.1
    mus.add(strings(STR[c], end - at + 0.3, 1.0, 0.4 if at < 11 else 0.1, 0.3, 1800), at, 0.18 + 0.06 * (at >= 11.24))
    if at < 11.2: arp(at, end, c, 0.26, bright=0.5)
    else:
        for j, x in enumerate(np.arange(at, end - 0.05, E8 * 2)):
            strum(mus, CH[c], x, 0.24, dur=1.3, bright=0.6); strum(mus, CH[c][2:], x + E8, 0.11, up=True, dur=0.8, bright=0.6)
mus.add(rev_cymbal(1.0, 1.0), 10.25, 0.08)
mus.add(timp(hz('C2') * 2, 1.0, 1.6), 11.24, 0.34); mus.add(boom(1.6, 0.6, 70, 40), 11.24, 0.18)
for x in np.arange(11.24, 14.05, E8 / 2): mus.add(shaker(0.6 + 0.4 * (round(x / (E8 / 2)) % 2 == 0)), x, 0.03, pan=0.35)
for at, nm in [(11.3, 'G5'), (11.6, 'E5'), (11.9, 'C5'), (12.2, 'E5'), (12.5, 'A5'), (12.85, 'G5'), (13.1, 'F5'), (13.45, 'A5'), (13.75, 'C6')]:
    mus.add(piano(hz(nm), 1.4, 0.42), at, 0.2, pan=0.15)
# --- 14.1-19.2  a 4 km runway, a terminal for millions: grand build ---
GRAND = [(14.1, 'C'), (15.04, 'G'), (16.12, 'Am'), (17.08, 'F'), (18.16, 'G')]
for i, (at, c) in enumerate(GRAND):
    end = GRAND[i + 1][0] if i + 1 < len(GRAND) else 19.15
    mus.add(strings(STR[c] + [STR[c][-1][:-1] + str(int(STR[c][-1][-1]) + 1)], end - at + 0.2, 1.0, 0.12, 0.2, 2200), at, 0.22 + 0.025 * i)
    mus.add(timp(hz(STR[c][0]) * 2, 0.9, 1.4), at, 0.26)
    for x in np.arange(at, end - 0.05, E8): mus.add(gtr(hz(CH[c][0]) * 2, 0.5, 0.5, vel=0.7), x, 0.1, pan=-0.3)
    strum(mus, CH[c], at, 0.2, dur=1.6, bright=0.6)
for x, v in [(17.38, 0.6), (17.69, 0.5), (18.0, 0.7), (18.16, 0.8), (18.47, 0.6), (18.63, 0.7), (18.79, 0.8), (18.94, 0.9)]: mus.add(tom(v, 95), x, 0.18, pan=0.2)
mus.add(riser(1.4, 1.0, 300, 6000), 17.75, 0.1)
# 19.2 "But there was one problem."  everything stops; a low pluck
mus.add(pluck(hz('A1'), 2.0, 0.3, 0.996), 19.27, 0.35)
# --- 19.25-23.55  the problem: sparse, slightly comic pizzicato ---
PIZ = ['A3', None, 'C4', None, 'E4', 'D4', None, 'B3', 'A3', None, 'E3', None, 'G#3', None, 'B3', None]
for i, x in enumerate(np.arange(20.3, 23.5, E8)):
    nm = PIZ[i % 16]
    if nm and not (22.2 < x < 22.6): mus.add(pluck(hz(nm), 0.35, 0.25, 0.99), x, 0.3, pan=-0.2)
for j, nm in enumerate(['E4', 'D4', 'C4', 'B3', 'A3']): mus.add(pluck(hz(nm), 0.4, 0.25, 0.99), 22.3 + j * 0.07, 0.24, pan=0.2)  # the yawn
mus.add(pad(['A2', 'E3'], 3.4, 1.0, 1.0, 0.8), 20.2, 0.1)
# --- 23.55-28.35  a handful of passengers: melancholy guitar ---
MEL = [(23.55, 'Am'), (24.84, 'Dm'), (26.02, 'E'), (27.06, 'Am')]
for i, (at, c) in enumerate(MEL):
    end = MEL[i + 1][0] if i + 1 < len(MEL) else 28.3
    arp(at, end, c, 0.28, step=E8, bright=0.35)
    mus.add(strings(STR[c], end - at + 0.4, 1.0, 0.5, 0.4, 1300), at, 0.14)
for at, nm in [(23.6, 'E5'), (24.25, 'C5'), (24.9, 'D5'), (25.55, 'F5'), (26.05, 'E5'), (26.7, 'B4'), (27.1, 'C5'), (27.75, 'A4')]:
    mus.add(piano(hz(nm), 1.8, 0.4), at, 0.2, pan=0.15)
# --- 28.35-29.5  airlines leave: held chord under the jet ---
mus.add(strings(STR['F'], 1.3, 1.0, 0.2, 0.4, 1500), 28.3, 0.18); mus.add(strings(STR['E'], 0.7, 1.0, 0.1, 0.2, 1500), 29.05, 0.16)
# --- 29.5-33.05  April 2012: Andalusian cadence falling, then the lights go out ---
CL = [(29.5, 'Am'), (30.35, 'G'), (31.18, 'F'), (31.94, 'E')]
for i, (at, c) in enumerate(CL):
    end = CL[i + 1][0] if i + 1 < len(CL) else 32.4
    mus.add(strings(STR[c], end - at + 0.3, 1.0, 0.25, 0.25 if i < 3 else 0.06, 1400), at, 0.24)
    strum(mus, CH[c], at, 0.22, spread=0.03, dur=2.0, bright=0.35)
mus.add(boom(2.6, 0.8, 50, 26), 32.36, 0.5)
mus.add(pad(['E2', 'B2'], 1.1, 1.0, 0.1, 0.6), 32.36, 0.14)
# --- 33.05-35.0  the craziest part: suspense ostinato (E - F half step) and a riser ---
for i, x in enumerate(np.arange(33.1, 34.95, E8 / 2)):
    mus.add(pluck(hz(['E2', 'E2', 'F2', 'E2'][i % 4]), 0.3, 0.3, 0.985), x, 0.3 * (0.6 + 0.4 * (x - 33.1) / 1.85), pan=-0.15)
mus.add(strings(['E3', 'F3'], 1.95, 1.0, 1.2, 0.05, 1500), 33.05, 0.14)
mus.add(riser(1.8, 1.0, 250, 6000), 33.15, 0.12); mus.add(rev_cymbal(1.2, 1.0), 33.8, 0.1)
# --- 35.0-38.2  the court auction: curious pizzicato over a clock ---
mus.add(timp(hz('A2'), 0.8, 1.4), 35.0, 0.3); mus.add(boom(1.5, 0.6, 60, 35), 35.0, 0.2)
AUCP = [(35.0, 'Am', ['A3', 'C4', 'E4', 'C4']), (35.98, 'Dm', ['D4', 'F4', 'A4', 'F4']), (36.84, 'E', ['E3', 'G#3', 'B3', 'D4']), (37.62, 'Am', ['A3', 'C4', 'E4', 'A4'])]
for i, (at, c, pat) in enumerate(AUCP):
    end = AUCP[i + 1][0] if i + 1 < len(AUCP) else 38.2
    for k, x in enumerate(np.arange(at, end - 0.04, E8)): mus.add(pluck(hz(pat[k % 4]), 0.4, 0.3, 0.99), x, 0.26, pan=-0.2)
    mus.add(strings(STR[c], end - at + 0.2, 1.0, 0.3, 0.2, 1300), at, 0.13)
# --- 38.2-39.72  the only bid: tension to the gavel ---
mus.add(strings(['A2', 'E3', 'A3', 'Bb3'], 1.4, 1.0, 1.0, 0.04, 1600), 38.2, 0.18)
mus.add(riser(1.35, 1.0, 250, 7000), 38.25, 0.14)
for x in np.arange(38.25, 39.55, E8 / 2): mus.add(pluck(hz('A2'), 0.25, 0.35, 0.98), x, 0.2 * (0.5 + 0.5 * (x - 38.25) / 1.3), pan=-0.1)
G = 39.72
mus.add(boom(3.0, 1.0, 60, 28), G, 0.6); mus.add(timp(hz('A2'), 1.0, 2.0), G, 0.4)
mus.add(strings(['A1', 'E2', 'A2', 'E3', 'A3'], 0.9, 1.0, 0.01, 0.8, 2200), G, 0.24)
# --- 40.6-47.0  built for millions, sold for less than a car: the opening motif returns, slower ---
mus.add(pad(['A2', 'E3', 'C4'], 2.0, 1.0, 0.8, 0.8), 40.6, 0.12)
END_C = [(40.72, 'Am'), (41.68, 'F'), (42.32, 'G'), (43.34, 'E')]
for i, (at, c) in enumerate(END_C):
    end = END_C[i + 1][0] if i + 1 < len(END_C) else 45.25
    arp(at, end, c, 0.27, step=E8 * 1.2, bright=0.35)
    mus.add(strings(STR[c], end - at + 0.3, 1.0, 0.5, 0.4, 1300), at, 0.12)
for at, nm in [(40.75, 'E5'), (41.25, 'C5'), (41.7, 'A4'), (42.35, 'B4'), (42.85, 'D5'), (43.4, 'G#4'), (44.25, 'B4')]:
    mus.add(piano(hz(nm), 2.0, 0.4), at, 0.2, pan=0.15)
FIN = 45.3
mus.add(boom(2.8, 0.8, 52, 26), FIN, 0.4)
strum(mus, CH['Am'], FIN, 0.3, spread=0.035, dur=3.2, bright=0.4)
mus.add(strings(['A2', 'E3', 'A3', 'C4', 'E4'], 1.75, 1.0, 0.15, 1.2, 1400), FIN, 0.22)
mus.add(bell(hz('A5'), 2.5, 0.7), FIN + 0.45, 0.06); mus.add(bell(hz('E5'), 2.2, 0.6), FIN + 0.9, 0.045)
music = reverb(mus.y, 2.2, 0.26)
# per-section balance (dB)
SECT = [(0, 0), (6.1, 0), (6.25, 3), (8.4, 3), (8.5, 0), (19.15, 0), (19.3, 2), (23.5, 2), (23.6, 1), (28.3, 1), (28.4, -2), (29.45, -2), (29.6, 1), (40.6, 1), (40.7, 2), (DUR, 2)]
music *= 10 ** (env_pts(SECT) / 20)

# ================= SOUND EFFECTS =================
fx = Bus()
# 1. construction: distant steel clanks, a crane motor, the dump truck, a mixer drum, welding crackle
for x in [0.25, 0.62, 1.05, 1.31, 1.9, 2.3, 2.62]: fx.add(metal_clank(rng.uniform(0.6, 1), rng.uniform(1000, 1600)), x, 0.035, pan=rng.uniform(-0.5, 0.3))
fx.add(motor(3.2, 92) * seg(int(3.2 * SR), 0.4, 0.3), 0.0, 0.02, pan=0.25)
fx.add(engine(3.3, 24, lp=420) * env_pts([(0, 0.6), (1.5, 1), (3.3, 0.8)], int(3.3 * SR)), 0.0, 0.06, pan=-0.5)
fx.add(engine(3.2, 18, lp=300), 0.0, 0.03, pan=0.15)
fx.add(rustle(3.0, 1.0, 60, 3000, 11000, 21) * (0.5 + 0.5 * np.sin(2 * np.pi * 1.7 * tt(int(3.0 * SR))) ** 2), 0.0, 0.012, pan=0.1)
# 2. the dream: a PA chime, travellers' footsteps and suitcase wheels
fx.add(chime(hz('E5'), hz('C5')), 3.25, 0.05, pan=-0.3)
for p in range(14):
    t0 = 3.0 + rng.uniform(0, 0.5); per = 0.62 / rng.uniform(1.15, 1.5); pn = rng.uniform(-0.8, 0.8)
    for x in np.arange(t0, 6.3, per): fx.add(footstep(rng.uniform(0.4, 1)), x, 0.012, pan=pn)
for k in range(6): fx.add(wheels(3.2, 1.0, rng.uniform(0.35, 0.5)), 3.0 + rng.uniform(0, 0.2), 0.012, pan=rng.uniform(-0.7, 0.7))
for x in np.arange(5.55, 6.3, 0.27): fx.add(footstep(1.0), x, 0.04, pan=0.55)   # the traveller passing the lens
fx.add(wheels(0.9, 1.0, 0.3), 5.5, 0.03, pan=0.55)
# 3. empty: one far-off announcement chime echoing through nothing
fx.add(chime(hz('E5'), hz('C5')), 6.6, 0.014, pan=0.4)
# 4. aerial: skylarks over the plain
fx.add(lark(1.0, 1.4, 31), 8.7, 0.018, pan=-0.4); fx.add(lark(0.8, 1.2, 32), 9.9, 0.014, pan=0.5)
# 5. ribbon: snip, applause and cheer, the confetti cannon, confetti settling
CUT = 11.24
fx.add(snip(1.0), CUT - 0.05, 0.12, pan=0.0)
ap = applause(3.2, 1.0, 18, 4.4, 5); ap *= env_pts([(0, 0), (0.25, 1), (2.2, 0.9), (3.2, 0.25)], ap.shape[1])
fx.add(ap, CUT + 0.12, 0.12)
fx.add(cheer(2.2, 1.0, 6), CUT + 0.15, 0.04)
fx.add(pop(1.0), 12.4, 0.1, pan=0.1); fx.add(rustle(1.7, 1.0, 120, 3000, 11000, 7) * seg(int(1.7 * SR), 0.05, 0.6), 12.45, 0.03, pan=0.05)
# 6. runway: wind rush as the camera races along
rush = filt(nz(int(2.3 * SR)), 200, 3500) * env_pts([(0, 0), (0.3, 0.6), (2.0, 1.0), (2.3, 0.2)], int(2.3 * SR))
fx.add(norm(rush), 14.05, 0.05)
# 7. hall: two travellers far away, footsteps and wheels in a big space
for k, (pn, ph) in enumerate([(-0.3, 0.0), (-0.1, 0.17)]):
    for x in np.arange(16.15 + ph, 19.3, 0.52): fx.add(footstep(0.8), x, 0.012, pan=pn)
    fx.add(wheels(3.1, 1.0, 0.4), 16.15, 0.01, pan=pn)
# 9. desk: the agent's yawn
fx.add(breath(0.85, 1.0), 22.25, 0.03, pan=0.1)
# 10. apron: footsteps of the five passengers on concrete, two roller cases
for j in range(5):
    pn = 0.1 * j - 0.3
    for x in np.arange(23.6 + 0.09 * j, 28.4, 0.46 + 0.01 * j): fx.add(footstep(rng.uniform(0.5, 0.9), hard=False), x, 0.014 - 0.0015 * j, pan=pn)
for j in (0, 2, 4): fx.add(wheels(4.8, 1.0, 0.55), 23.55, 0.008, pan=0.1 * j - 0.3)
# 11. airlines leave: full-thrust takeoff
tk = jet(1.9, [(0, 0.5), (0.3, 1.0), (1.2, 1.0), (1.9, 0.0)], [(0, 3300), (1.9, 3500)], 3000)
tk_st = np.stack([tk * np.cos((np.linspace(-0.4, 0.5, len(tk)) + 1) * np.pi / 4), tk * np.sin((np.linspace(-0.4, 0.5, len(tk)) + 1) * np.pi / 4)])
fx.add(tk_st, 28.3, 0.16)
fx.add(filt(nz(int(1.6 * SR)), 25, 110) * env_pts([(0, 0), (0.2, 1), (1.6, 0)], int(1.6 * SR)), 28.35, 0.1)
# 12. closing: chain, padlock, sign swinging, footsteps leaving, breakers clunk off one by one
LOCK = 30.95
fx.add(chain_rattle(0.85, 1.0), LOCK - 0.8, 0.045, pan=0.05)
fx.add(lock_click(1.0), LOCK, 0.12, pan=0.05)
fx.add(creak(0.5, 1.0, 160), LOCK + 0.08, 0.02, pan=0.0); fx.add(chain_rattle(0.4, 0.6, 20, 11), LOCK + 0.05, 0.025)
for x in step_times(31.6, 33.6, 6.55, 0.62): fx.add(footstep(0.9), x, 0.045 * (1.0 if x < 33.0 else 0.5), pan=0.15 + 0.3 * (x - 31.6) / 2)
for i, x in enumerate([31.94, 32.08, 32.22, 32.36]): fx.add(clunk(1.0), x, 0.08 + 0.02 * (i == 3), pan=[-0.5, 0.5, -0.2, 0.2][i])
# 13. tumbleweed rolling past
tw_n = int(2.0 * SR); tw = rustle(2.0, 1.0, 140, 1200, 7000, 13) * np.sin(np.pi * tt(tw_n) / 2.0) ** 1.2
fx.add(np.stack([tw * np.cos((np.linspace(-0.8, 0.5, tw_n) + 1) * np.pi / 4), tw * np.sin((np.linspace(-0.8, 0.5, tw_n) + 1) * np.pi / 4)]), 33.05, 0.04)
# 14-15. auction: wall clock, chair creak, a paddle swish, the gavel
for x in np.arange(35.4, 40.6, 1.0): fx.add(tick_clock(0.8), x, 0.02, pan=0.45)
fx.add(creak(0.4, 0.7, 120), 36.3, 0.012, pan=-0.3)
fx.add(whoosh(0.3, 1.0), 38.6, 0.04, pan=0.3)
fx.add(gavel_hit(1.0), G, 0.32, pan=-0.05)
# 16. golden hour by the car: nothing but birds (in ambience)
fx.add(lark(0.7, 1.0, 33), 41.2, 0.008, pan=-0.6)
# overlay: split-flap tiles, ticket captions, boarding-pass cards, stamps, the end card
EV = json.load(open('events.json'))
for kind, at in EV:
    if kind == 'flap': fx.add(flapclack(rng.uniform(0.6, 1.0)), at, 0.016, pan=rng.uniform(-0.25, 0.25))
    elif kind == 'card': fx.add(paper(0.6, 0.18), at, 0.006)
    elif kind == 'paper': fx.add(paper(1.0, 0.32), at - 0.05, 0.06, pan=0.25)
    elif kind == 'stamp': fx.add(stamp_thud(1.0), at, 0.09, pan=0.2)
    elif kind == 'hdr': fx.add(whoosh(0.35), at - 0.18, 0.022)
    elif kind == 'end': fx.add(paper(0.8, 0.4), at - 0.1, 0.03)
fx.y = reverb(fx.y, 1.1, 0.12, seed=7)

# ================= AMBIENCE (per scene, crossfaded at the cuts) =================
amb = np.zeros((2, N)); t_all = tt(N)
def span_env(a, b, v=1.0):
    p = [(a, v)] if a <= 0 else [(a, 0), (a + F, v)]
    p += [(b, v), (b + F, 0)] if b < DUR else [(DUR, v)]
    return env_pts(p)
def bed(x_st, spans, gain): amb[:] += x_st * sum(span_env(*sp) for sp in spans) * gain
F = 0.3
def pts(*spans): return spans
wind = np.stack([norm(filt(nz(N), 150, 2200)), norm(filt(nz(N), 150, 2200))]) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.21 * t_all) * np.sin(2 * np.pi * 0.07 * t_all + 1))
bed(wind, pts((0, 3.0, 1.0), (8.45, 11.05, 1.0), (11.05, 14.1, 0.6), (14.1, 16.1, 0.8), (23.55, 28.35, 0.9), (28.35, 29.5, 0.7), (29.5, 33.05, 0.9), (33.05, 35.0, 1.3), (40.65, DUR, 0.7)), 0.035)
busy = np.stack([murmur(DUR, 1.0, 1, 8), murmur(DUR, 1.0, 2, 8)])
bed(busy, pts((3.0, 6.2, 1.0)), 0.05)
crowd = np.stack([murmur(DUR, 1.0, 3, 6), murmur(DUR, 1.0, 4, 6)])
bed(crowd, pts((11.05, 14.1, 0.6)), 0.03)
flagsnd = np.stack([flutter(DUR, 1.0, 11, 8), flutter(DUR, 1.0, 13, 9)])
bed(flagsnd, pts((11.05, 14.1, 1.0)), 0.012)
room = np.stack([norm(filt(nz(N), 40, 500) + 0.15 * np.sin(2 * np.pi * 100 * t_all)), norm(filt(nz(N), 40, 500))])
bed(room, pts((3.0, 6.2, 0.6), (6.2, 8.45, 1.0), (16.1, 19.25, 0.9), (19.25, 21.3, 1.0), (21.3, 23.55, 1.0)), 0.03)
larks = np.zeros((2, N))
for k, x in enumerate(np.arange(8.5, DUR - 1.5, 1.55)):
    l = lark(1.0, 1.3, 40 + k); i = int(x * SR); larks[:, i:i + len(l)] += pan_st(l, -0.6 if k % 2 else 0.5)
bed(larks, pts((8.45, 11.05, 1.0), (23.55, 28.35, 0.7), (40.65, DUR, 0.6)), 0.012)
apu = np.stack([norm(filt(nz(N), 300, 3000) + 0.3 * np.sin(2 * np.pi * 410 * t_all) + 0.2 * np.sin(2 * np.pi * 1240 * t_all))] * 2)
bed(apu, pts((23.55, 28.35, 1.0)), 0.012)
hum = np.stack([norm(0.6 * np.sin(2 * np.pi * 100 * t_all) + 0.3 * np.sin(2 * np.pi * 200 * t_all) + 0.2 * filt(nz(N), 100, 1500))] * 2)
lights_on = np.interp(t_all, [29.5, 31.94, 31.95, 32.08, 32.09, 32.22, 32.23, 32.36, 32.37], [1, 1, 0.75, 0.75, 0.5, 0.5, 0.25, 0.25, 0])
amb += hum * (lights_on * ((t_all >= 29.5) & (t_all < 33.05)) * np.clip((t_all - 29.5) / F, 0, 1)) * 0.012
crk = np.stack([crickets(DUR, 1.0, 2, 4400), crickets(DUR, 1.0, 3, 4700)])
bed(crk, pts((33.05, 35.0, 0.4), (40.65, DUR, 1.0)), 0.007)
hall = np.stack([norm(filt(nz(N), 60, 700)), norm(filt(nz(N), 60, 700))])
bed(hall, pts((35.0, 40.65, 1.0)), 0.022)
walla = np.stack([murmur(DUR, 1.0, 5, 3), murmur(DUR, 1.0, 6, 3)])
bed(walla, pts((35.0, 40.65, 1.0)), 0.009)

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
fo = int(0.5 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
sc = 0.89 / pk
np.savez('stems.npz', music=(music * music_g * (1 - 0.38 * duckv) * sc).astype(np.float32), fx=(fx.y * sc).astype(np.float32), amb=(amb * sc).astype(np.float32), voice=(voice * 0.95 * sc).astype(np.float32))
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')

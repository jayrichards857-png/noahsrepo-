# The man who built his own castle (Mynyddislwyn, Wales) short: original score + sound design + ambience, mixed under the narration.
# Everything is synthesized from scratch with numpy (no samples, no third-party music). Output: mix_raw.wav
import numpy as np, json, subprocess

SR = 44100
DUR = 52.0
N = int(DUR * SR)
rng = np.random.default_rng(2019)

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
def harp(f, dur=2.6, bright=0.55, decay=0.9975, vel=1.0):
    """Celtic harp: a bright Karplus-Strong string with a soft wooden body"""
    x = pluck(f, dur, bright, decay); n = len(x); t = tt(n)
    body = np.convolve(x, (np.sin(2 * np.pi * 180 * t[:2048]) * np.exp(-t[:2048] * 50)) * 0.015, 'full')[:n]
    return vel * norm(filt(x + body, 60, 7500, 2)) * np.minimum(1, t / 0.002)
def whistle(f, dur, vel=1.0, vib=0.006, att=0.05):
    """tin whistle: almost pure tone, a little second harmonic, breath noise, vibrato that arrives late"""
    n = int(dur * SR); t = tt(n); v = 1 + vib * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - 0.25) / 0.3, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * v) / SR
    x = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.05 * np.sin(3 * ph) + 0.06 * filt(nz(n), f * 0.8, f * 3)
    return vel * norm(x) * seg(n, att, min(0.12, dur * 0.3))
def melody(bus, notes, gain, pan=0.15, legato=1.02):
    for at, nm, d in notes: bus.add(whistle(hz(nm), d * legato), at, gain, pan=pan)
def bodhran(vel=1.0, f=88, dur=0.55):  # frame drum: deep skin thump + stick slap
    n = int(dur * SR); t = tt(n)
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 30))) / SR) * np.exp(-t * 9) + 0.35 * filt(nz(n), 300, 2500) * np.exp(-t * 60)
    return vel * norm(x) * np.minimum(1, t / 0.0008)
def stone_clack(vel=1.0, pitch=1.0):  # two stones knocking
    n = int(0.16 * SR); t = tt(n)
    x = sum(a * np.sin(2 * np.pi * f * pitch * t + rng.uniform(0, 6)) * np.exp(-t * d) for f, a, d in [(1900, 1, 70), (3150, 0.6, 90), (4700, 0.35, 120), (820, 0.5, 55)])
    x += 1.4 * filt(nz(n), 1200, 9000) * np.exp(-t * 260) + 0.6 * filt(nz(n), 80, 400) * np.exp(-t * 40)
    return vel * norm(x) * np.minimum(1, t / 0.0004)
def stone_thud(vel=1.0):  # a heavy stone settling onto a course
    n = int(0.4 * SR); t = tt(n)
    x = np.sin(2 * np.pi * np.cumsum(120 * (1 + 0.4 * np.exp(-t * 25))) / SR) * np.exp(-t * 18) + 0.8 * filt(nz(n), 200, 3000) * np.exp(-t * 45)
    c = stone_clack(0.7, 0.85); x[:len(c)] += 0.6 * c
    return vel * norm(x)
def scrape(dur, vel=1.0, lo=700, hi=5000, rate=60):  # stone grinding on stone
    n = int(dur * SR); t = tt(n); am = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * rate * t + 3 * np.sin(2 * np.pi * 3 * t)))
    return vel * norm(filt(nz(n), lo, hi) * am) * seg(n, 0.04, 0.08)
def metal_tray(vel=1.0):  # a stone dropped into a steel wheelbarrow tray
    n = int(0.9 * SR); t = tt(n)
    x = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * d) for f, a, d in [(310, 1, 7), (520, 0.7, 9), (870, 0.45, 12), (1330, 0.3, 16), (2050, 0.2, 22)])
    x += 1.2 * filt(nz(n), 400, 6000) * np.exp(-t * 90); c = stone_clack(0.8, 0.7); x[:len(c)] += 0.7 * c
    return vel * norm(x) * np.minimum(1, t / 0.0005)
def squeak(vel=1.0, dur=0.22, f=1250):  # wheelbarrow wheel squeak
    n = int(dur * SR); t = tt(n); fr = f * (1 + 0.25 * np.sin(np.pi * t / dur))
    ph = np.cumsum(fr) / SR; x = np.sin(2 * np.pi * ph) + 0.4 * np.sin(4 * np.pi * ph)
    return vel * norm(filt(x, 600, 4000, 2)) * np.sin(np.pi * t / dur) ** 2
def baa(vel=1.0, dur=0.75, f0=None):  # sheep bleat: buzzy voice with a fast tremolo, through two formants
    n = int(dur * SR); t = tt(n); f0 = f0 or rng.uniform(190, 260)
    f = f0 * (1 + 0.04 * np.sin(2 * np.pi * 7 * t)) * (1 - 0.08 * t / dur); ph = 2 * np.pi * np.cumsum(f) / SR
    src = sum(np.sin(k * ph) / k for k in range(1, 18)) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t))
    x = filt(src, 450, 1100, 2) + 0.7 * filt(src, 1800, 2800, 2)
    return vel * norm(x) * np.minimum(1, t / 0.04) * np.exp(-t * 1.2) * seg(n, 0.01, 0.15)
def caw(vel=1.0, dur=0.38):  # raven: harsh, nasal, falling
    n = int(dur * SR); t = tt(n); f = 520 * (1 - 0.25 * t / dur) * (1 + 0.03 * nz(n).cumsum() / np.sqrt(n))
    ph = 2 * np.pi * np.cumsum(f) / SR; src = 2 * ((ph / (2 * np.pi)) % 1) - 1
    x = filt(src, 900, 1700, 2) + 0.8 * filt(src, 2200, 3200, 2) + 0.3 * filt(nz(n), 1000, 4000)
    x *= 0.7 + 0.3 * np.sign(np.sin(2 * np.pi * 45 * t))
    return vel * norm(x) * np.sin(np.pi * t / dur) ** 0.6
def blackbird(vel=1.0, seed=1):  # a short fluted evening phrase
    r = np.random.default_rng(seed); x = np.zeros(int(1.4 * SR)); tm = 0.0
    for _ in range(r.integers(5, 8)):
        d = r.uniform(0.07, 0.18); m = int(d * SR); u = tt(m) / d; f0 = r.uniform(1600, 3200); f1 = f0 * r.uniform(0.8, 1.3)
        ph = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * u) / SR; i = int(tm * SR)
        if i + m < len(x): x[i:i + m] += np.sin(ph) * np.sin(np.pi * u) ** 1.5 * r.uniform(0.5, 1)
        tm += d + r.uniform(0.02, 0.08)
    return vel * norm(x)
def engine(dur, f0=26, vel=1.0, lp=500):
    n = int(dur * SR); t = tt(n); ph = 2 * np.pi * np.cumsum(np.full(n, f0) if np.isscalar(f0) else f0) / SR
    x = np.sign(np.sin(ph)) * 0.3 + np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.6 * filt(nz(n), 40, 300)
    return vel * norm(filt(x, 30, lp, 2))
def footstep(vel=1.0, soft=True):
    n = int(0.12 * SR); t = tt(n)
    x = filt(nz(n), 100, 1400 if soft else 3000) * np.exp(-t * 45) + 0.5 * np.sin(2 * np.pi * 80 * t) * np.exp(-t * 60)
    return vel * norm(x) * np.minimum(1, t / 0.002)
def zip_tie(vel=1.0, dur=0.28):  # a cable tie pulled tight: a ratchet of clicks that speeds up
    n = int(dur * SR); x = np.zeros(n); tm = 0.0; k = 0
    while tm < dur - 0.01:
        c = click(0.6 + 0.4 * (k % 2), 0.006, 1800 + 40 * k, 9000); i = int(tm * SR); x[i:i + len(c)] += c[:max(0, n - i)]; tm += 0.022 * (1 - 0.6 * tm / dur); k += 1
    return vel * norm(x)
def door(vel=1.0):  # car door shutting
    n = int(0.5 * SR); t = tt(n)
    x = np.sin(2 * np.pi * np.cumsum(70 * (1 + 0.5 * np.exp(-t * 40))) / SR) * np.exp(-t * 14) + 0.6 * filt(nz(n), 200, 3000) * np.exp(-t * 70)
    c = click(1.0, 0.01, 2000, 8000); x[:len(c)] += 0.5 * c
    return vel * norm(x)
def scribble(dur, vel=1.0):  # pen on a clipboard
    n = int(dur * SR); t = tt(n); am = np.clip(np.sin(2 * np.pi * 7 * t + 2 * np.sin(2 * np.pi * 1.3 * t)), 0, 1) ** 0.5
    return vel * norm(filt(nz(n), 2500, 9000) * am) * seg(n, 0.03, 0.05)
def crackle(dur, vel=1.0, rate=22, seed=12):  # wood fire
    r = np.random.default_rng(seed); n = int(dur * SR); x = 0.35 * filt(r.standard_normal(n), 80, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.8 * tt(n)))
    for _ in range(int(rate * dur)):
        m = int(r.uniform(0.003, 0.02) * SR); i = r.integers(0, n - m); x[i:i + m] += r.uniform(0.3, 1.2) * filt(r.standard_normal(m), 1500, 9000) * np.exp(-tt(m) * 400)
    return vel * norm(x)
def shimmer(dur, vel=1.0, base='D6'):  # magic sparkle: a cascade of tiny bells
    x = np.zeros(int(dur * SR) + int(2.5 * SR)); scale = ['D6', 'E6', 'F#6', 'A6', 'B6', 'D7', 'E7', 'F#7']
    for k in range(int(dur * 14)):
        b = bell(hz(scale[(k * 3) % len(scale)]), 1.2, 0.6); i = int(k / 14 * SR); x[i:i + len(b)] += b * (0.5 + 0.5 * (k % 2))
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
def stamp_thud(vel=1.0):
    n = int(0.35 * SR); t = tt(n)
    x = np.sin(2 * np.pi * np.cumsum(110 * (1 + np.exp(-t * 40))) / SR) * np.exp(-t * 22) + 0.8 * filt(nz(n), 400, 5000) * np.exp(-t * 90)
    return vel * norm(x)
def seal_press(vel=1.0):  # wax seal: a soft squash and a dull knock
    n = int(0.4 * SR); t = tt(n)
    x = 0.8 * np.sin(2 * np.pi * np.cumsum(140 * (1 + 0.8 * np.exp(-t * 30))) / SR) * np.exp(-t * 20) + 0.5 * filt(nz(n), 300, 2500) * np.exp(-t * 25)
    return vel * norm(x)
def poof(vel=1.0, dur=0.7):  # the ghost crew vanishing: a soft airy burst with a falling shimmer
    n = int(dur * SR); t = tt(n)
    x = filt(nz(n), 500, 7000) * np.exp(-t * 7) * np.minimum(1, t / 0.01) + 0.4 * np.sin(2 * np.pi * np.cumsum(1800 * np.exp(-t * 3)) / SR) * np.exp(-t * 5)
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

# ================= SCORE: original Welsh-flavoured folk (harp, whistle, strings, frame drum), D major / B minor =================
mus = Bus()
E8 = 0.2778                      # an eighth note in 6/8 at 72 dotted-crotchets a minute; a bar is 1.667 s
ST = {'D': ['D3', 'A3', 'D4', 'F#4'], 'A': ['A2', 'E3', 'A3', 'C#4'], 'Bm': ['B2', 'F#3', 'B3', 'D4'], 'G': ['G2', 'D3', 'G3', 'B3'], 'Em': ['E3', 'B3', 'E4', 'G4'], 'F#m': ['F#2', 'C#3', 'F#3', 'A3'], 'A/C#': ['C#3', 'E3', 'A3', 'C#4']}
HA = {'D': ['D3', 'A3', 'D4', 'F#4', 'A4', 'F#4'], 'A': ['A2', 'E3', 'A3', 'C#4', 'E4', 'C#4'], 'Bm': ['B2', 'F#3', 'B3', 'D4', 'F#4', 'D4'], 'G': ['G2', 'D3', 'G3', 'B3', 'D4', 'B3'],
      'Em': ['E3', 'B3', 'E4', 'G4', 'B4', 'G4'], 'F#m': ['F#2', 'C#3', 'F#3', 'A3', 'C#4', 'A3'], 'A/C#': ['C#3', 'E3', 'A3', 'C#4', 'E4', 'C#4']}
def harp_arp(at, end, chord, gain, step=E8, pan=-0.2, bright=0.55, up=1):
    for k, x in enumerate(np.arange(at, end - 0.03, step)):
        nm = HA[chord][k % 6]; f = hz(nm) * (2 if up == 2 and k % 6 >= 3 else 1)
        mus.add(harp(f, 2.2, bright, vel=0.75 + 0.25 * (k % 6 == 0)), x, gain, pan=pan)
def chords(seq, end, gain, att=0.4, rel=0.4, bright=1500, harp_g=0.0, step=E8, up=1):
    for i, (at, c) in enumerate(seq):
        e = seq[i + 1][0] if i + 1 < len(seq) else end
        mus.add(strings(ST[c], e - at + 0.3, 1.0, att, rel, bright), at, gain)
        if harp_g: harp_arp(at, e, c, harp_g, step, up=up)
# --- 0-4.0  "A man built an entire castle with his own two hands": wonder ---
mus.add(boom(2.6, 0.5, 60, 30), 0.0, 0.25)
mus.add(pad(['D2', 'A2', 'D3'], 4.4, 1.0, 0.6, 1.0), 0.0, 0.16)
chords([(0.0, 'D'), (1.45, 'G'), (2.72, 'D')], 4.0, 0.14, 0.6, 0.5, 1400, harp_g=0.24, up=2)
melody(mus, [(0.55, 'F#5', 0.5), (1.1, 'A5', 0.35), (1.45, 'B5', 0.9), (2.5, 'A5', 0.3), (2.85, 'F#5', 0.5), (3.4, 'E5', 0.5)], 0.16)
mus.add(bodhran(0.6), 1.45, 0.14); mus.add(bodhran(0.5, 80), 2.72, 0.12)
# --- 4.0-6.45  Mikey Allen: warm folk ---
chords([(4.0, 'Bm'), (4.83, 'G'), (5.66, 'A')], 6.45, 0.15, 0.3, 0.4, 1500, harp_g=0.22)
melody(mus, [(4.1, 'D5', 0.5), (4.65, 'F#5', 0.35), (5.0, 'E5', 0.6), (5.7, 'C#5', 0.35), (6.05, 'E5', 0.4)], 0.14)
# --- 6.45-8.0  the dream: shimmer as the golden castle appears ---
mus.add(strings(['D3', 'A3', 'E4', 'F#4', 'A4'], 1.8, 1.0, 0.5, 0.6, 2400), 6.45, 0.16)
mus.add(shimmer(0.7, 1.0), 6.9, 0.07, pan=0.2); mus.add(riser(0.5, 1.0, 600, 7000), 6.45, 0.05)
mus.add(bell(hz('A5'), 2.0, 0.6), 7.0, 0.07); mus.add(bell(hz('D6'), 2.0, 0.5), 7.25, 0.05)
melody(mus, [(7.0, 'A5', 0.45), (7.5, 'D6', 0.6)], 0.12)
# --- 8.0-11.6  the Welsh countryside: the full band, majestic ---
WAL = [(8.0, 'D'), (8.9, 'A'), (9.8, 'Bm'), (10.7, 'G')]
chords(WAL, 11.6, 0.2, 0.3, 0.4, 2000, harp_g=0.22, up=2)
for at, c in WAL: mus.add(strings([ST[c][0][:-1] + '2'] if c != 'A' else ['A1'], 0.95, 1.0, 0.05, 0.3, 600), at, 0.12)
for x in np.arange(8.0, 11.55, E8 * 3): mus.add(bodhran(0.8), x, 0.15); mus.add(bodhran(0.4, 120, 0.3), x + E8 * 2, 0.08)
melody(mus, [(8.05, 'D6', 0.4), (8.45, 'C#6', 0.25), (8.7, 'A5', 0.55), (9.3, 'E5', 0.4), (9.8, 'F#5', 0.6), (10.45, 'D5', 0.25), (10.7, 'B4', 0.4), (11.1, 'D5', 0.45)], 0.15)
mus.add(rev_cymbal(1.0, 1.0), 10.6, 0.05)
# --- 11.6-13.2  without a construction crew: the band drops to a thin line; nothing after the poof ---
mus.add(strings(['B2', 'F#3', 'D4'], 1.1, 1.0, 0.1, 0.2, 1200), 11.6, 0.12)
for k, x in enumerate(np.arange(11.62, 12.6, E8)): mus.add(harp(hz(['B3', 'D4', 'F#4'][k % 3]), 1.0, 0.5, vel=0.6), x, 0.14, pan=-0.2)
mus.add(harp(hz('B2'), 2.2, 0.4), 12.75, 0.2)
# --- 13.2-17.5  years of collecting and setting stones: a building jig ---
BLD = [(13.2, 'D'), (14.03, 'G'), (14.87, 'D'), (15.7, 'A'), (16.53, 'Bm'), (17.0, 'A')]
chords(BLD, 17.5, 0.12, 0.2, 0.3, 1600, harp_g=0.2)
for x in np.arange(13.2, 17.45, E8 * 3): mus.add(bodhran(0.7), x, 0.12); mus.add(bodhran(0.35, 125, 0.25), x + E8, 0.05); mus.add(bodhran(0.45, 110, 0.3), x + E8 * 2, 0.07)
melody(mus, [(13.3, 'A4', 0.25), (13.6, 'D5', 0.25), (13.85, 'F#5', 0.5), (14.45, 'E5', 0.25), (14.75, 'D5', 0.5), (15.4, 'B4', 0.25), (15.7, 'C#5', 0.5), (16.3, 'E5', 0.25), (16.55, 'D5', 0.6), (17.15, 'C#5', 0.3)], 0.11)
# --- 17.5-20.35  day after day: faster, rising ---
TL = [(17.5, 'D'), (18.21, 'Em'), (18.92, 'F#m'), (19.63, 'G')]
chords(TL, 20.35, 0.14, 0.15, 0.2, 2000, harp_g=0.18, step=E8 / 2)
for x in np.arange(17.5, 20.3, E8): mus.add(bodhran(0.5 + 0.3 * ((x - 17.5) / 2.85)), x, 0.1)
mus.add(riser(1.6, 1.0, 300, 6500), 18.75, 0.08)
# --- 20.35-23.0  2019 -> 2023: the wipe swells, then lands ---
mus.add(strings(['G2', 'D3', 'G3', 'B3', 'D4'], 2.3, 1.0, 1.2, 0.2, 1800), 20.35, 0.16)
mus.add(riser(1.6, 1.0, 250, 7000), 20.9, 0.1)
LAND = 22.55
mus.add(boom(2.4, 0.7, 62, 32), LAND, 0.3); mus.add(timp(hz('D2'), 1.0, 1.8), LAND, 0.3)
mus.add(strings(['D2', 'A2', 'D3', 'F#3', 'A3', 'D4'], 0.6, 1.0, 0.02, 0.5, 2400), LAND, 0.2)
melody(mus, [(LAND, 'D6', 0.5)], 0.13)
# --- 23.0-25.6  straight out of medieval times: low and noble ---
mus.add(strings(['D2', 'A2', 'D3', 'F#3'], 1.4, 1.0, 0.3, 0.4, 900), 23.0, 0.2); mus.add(strings(['C2', 'G2', 'C3', 'E3'], 1.4, 1.0, 0.3, 0.6, 900), 24.3, 0.2)
for x in [23.0, 23.83, 24.3, 25.13]: mus.add(bodhran(0.7, 70, 0.8), x, 0.14)
melody(mus, [(23.15, 'A4', 0.6), (23.8, 'D5', 0.45), (24.3, 'C5', 0.6), (24.95, 'G4', 0.6)], 0.13)
# --- 25.6-28.75  he built its walls, added towers: the jig returns, climbing ---
B2 = [(25.6, 'D'), (26.43, 'G'), (27.26, 'A'), (27.75, 'Bm'), (28.25, 'A')]
chords(B2, 28.75, 0.13, 0.15, 0.2, 1800, harp_g=0.2)
for x in np.arange(25.6, 28.7, E8 * 3): mus.add(bodhran(0.7), x, 0.12); mus.add(bodhran(0.45, 110, 0.3), x + E8 * 2, 0.07)
for k, x in enumerate(np.arange(27.75, 28.7, E8 / 2)): mus.add(harp(hz(['B3', 'D4', 'F#4', 'A4', 'B4', 'D5', 'F#5', 'A5'][k % 8]), 1.0, 0.6, vel=0.7), x, 0.14, pan=0.2)
# --- 28.75-31.5  his dream became reality: warm resolution ---
RE = [(28.75, 'G'), (29.4, 'D'), (30.05, 'A'), (30.62, 'D')]
chords(RE, 31.6, 0.2, 0.4, 0.6, 1800, harp_g=0.2, up=2)
melody(mus, [(28.85, 'B5', 0.5), (29.4, 'A5', 0.55), (30.05, 'E5', 0.5), (30.62, 'F#5', 0.85)], 0.15)
mus.add(bell(hz('D6'), 2.4, 0.6), 30.62, 0.06); mus.add(bell(hz('A5'), 2.4, 0.5), 30.95, 0.04)
# --- 31.5-35.2  "But building a castle wasn't as simple...": the music stops, then a wry, uncertain pizzicato ---
mus.add(harp(hz('B1'), 2.4, 0.35), 31.88, 0.28)
PIZ = ['B3', None, 'D4', None, 'F#4', 'E4', None, 'C#4', 'B3', None, 'F#3', None, 'A#3', None, 'C#4', None]
for i, x in enumerate(np.arange(32.45, 35.15, E8)):
    nm = PIZ[i % 16]
    if nm: mus.add(pluck(hz(nm), 0.35, 0.3, 0.99), x, 0.24, pan=-0.2)
mus.add(pad(['B2', 'F#3'], 3.0, 1.0, 1.0, 0.6), 32.2, 0.08)
# --- 35.2-40.4  the council: suspense, a ticking pulse, a dissonant hold, the stamp ---
mus.add(timp(hz('B1'), 0.8, 1.6), 35.2, 0.25); mus.add(boom(1.6, 0.5, 55, 32), 35.2, 0.18)
for i, x in enumerate(np.arange(35.25, 40.3, E8 * 1.5)): mus.add(pluck(hz(['B1', 'B1', 'C2', 'B1'][i % 4]), 0.32, 0.3, 0.985), x, 0.24, pan=-0.1)
mus.add(strings(['B2', 'F#3', 'C4'], 3.2, 1.0, 1.5, 0.3, 1300), 35.3, 0.12)
mus.add(strings(['B2', 'F3', 'C4', 'D4'], 2.0, 1.0, 0.6, 0.5, 1500), 38.45, 0.14)
mus.add(boom(2.0, 0.6, 58, 30), 38.5, 0.22)
# --- 40.4-45.1  a major controversy: driving tension, building to "controversy" ---
CO = [(40.4, 'Bm'), (41.6, 'G'), (42.8, 'Em'), (43.8, 'F#m')]
chords(CO, 45.1, 0.15, 0.3, 0.3, 1600)
for x in np.arange(40.4, 45.0, E8 * 1.5): mus.add(bodhran(0.6 + 0.3 * ((x - 40.4) / 4.6), 85), x, 0.13)
for i, x in enumerate(np.arange(40.45, 44.95, E8 / 2)): mus.add(pluck(hz(['B2', 'F#3', 'B3', 'F#3'][i % 4]), 0.25, 0.4, 0.985), x, 0.13, pan=0.2)
mus.add(riser(1.5, 1.0, 300, 7000), 42.3, 0.08); mus.add(timp(hz('F#2'), 1.0, 1.6), 43.8, 0.3); mus.add(boom(2.0, 0.6, 60, 30), 43.8, 0.2)
# --- 45.1-52.0  one man, his very own castle: the opening returns, gentle, and resolves ---
mus.add(pad(['D3', 'A3', 'D4'], 4.4, 1.0, 1.0, 1.0), 45.1, 0.1)
chords([(45.1, 'G'), (46.0, 'D'), (46.9, 'A'), (47.8, 'Bm'), (48.6, 'G')], 49.3, 0.15, 0.5, 0.6, 1400, harp_g=0.2, step=E8 * 1.15)
melody(mus, [(45.25, 'B4', 0.6), (46.0, 'A4', 0.5), (46.6, 'D5', 0.3), (46.95, 'E5', 0.6), (47.8, 'F#5', 0.6), (48.6, 'D5', 0.55)], 0.13)
FIN = 49.3
mus.add(boom(2.6, 0.6, 55, 28), FIN, 0.3)
for k, nm in enumerate(['D3', 'A3', 'D4', 'F#4', 'A4', 'D5']): mus.add(harp(hz(nm), 3.2, 0.5), FIN + k * 0.06, 0.16, pan=-0.2 + 0.08 * k)
mus.add(strings(['D2', 'A2', 'D3', 'F#3', 'A3', 'D4'], 2.6, 1.0, 0.2, 1.4, 1500), FIN, 0.2)
mus.add(whistle(hz('D6'), 2.0, vel=1.0), FIN + 0.35, 0.1, pan=0.15)
mus.add(bell(hz('A5'), 2.5, 0.6), FIN + 0.6, 0.05)
music = reverb(mus.y, 2.4, 0.3)
SECT = [(0, 0), (31.5, 0), (31.7, 1.5), (35.1, 1.5), (35.3, 0), (DUR, 0)]
music *= 10 ** (env_pts(SECT) / 20)

# ================= SOUND EFFECTS =================
fx = Bus()
# 1. reveal: sheep on the hill
fx.add(baa(1.0, 0.8, 230), 0.9, 0.035, pan=-0.6); fx.add(baa(0.8, 0.6, 205), 2.25, 0.025, pan=0.5)
# 2. hands: glove on stone, the stone lowered, set, pressed
fx.add(scrape(0.3, 0.8, 1500, 7000, 30), 2.85, 0.02, pan=-0.1)
fx.add(stone_thud(1.0), 3.3, 0.13, pan=-0.1); fx.add(scrape(0.3, 0.7, 700, 4000, 50), 3.55, 0.03, pan=-0.1)
# 3-4. mikey: a sheep; the dream: a soft whoosh
fx.add(baa(0.7, 0.7, 250), 5.3, 0.02, pan=0.6)
fx.add(whoosh(0.6, 1.0), 6.75, 0.03, pan=0.0)
# 5. aerial: air rushing past
rush = filt(nz(int(3.7 * SR)), 250, 3000) * env_pts([(0, 0), (0.6, 0.7), (2.4, 1.0), (3.4, 0.6), (3.7, 0)], int(3.7 * SR))
fx.add(norm(rush), 7.95, 0.035)
fx.add(baa(0.6, 0.6, 220), 11.0, 0.015, pan=-0.3)
# 6. crew: the ghost crew's distant, filtered work noise; then the poof and silence
gw = filt(engine(1.1, 22, lp=380) + 0.3 * norm(filt(nz(int(1.1 * SR)), 1000, 3000)), 60, 1200) * seg(int(1.1 * SR), 0.2, 0.05)
fx.add(reverb(np.stack([gw, gw]), 1.4, 0.6, seed=4), 11.55, 0.035)
for x in [11.75, 12.05, 12.4]: fx.add(scrape(0.12, 0.6, 500, 2500), x, 0.012, pan=0.3)
fx.add(poof(1.0), 12.6, 0.07); fx.add(squeak(0.8), 12.9, 0.02, pan=0.15)
# 7. collect: lifting the stone, dropping it into the barrow
fx.add(scrape(0.35, 0.8, 600, 4000, 40), 13.55, 0.03, pan=-0.2)
fx.add(metal_tray(1.0), 14.8, 0.12, pan=0.2)
# 8. wall: lowered carefully, set, wiggled into place, tapped twice
fx.add(stone_thud(0.9), 16.35, 0.11, pan=-0.15); fx.add(scrape(0.5, 0.7, 600, 3500, 22), 16.4, 0.04, pan=-0.15)
for x in [17.11, 17.4]: fx.add(stone_clack(0.8, 0.75), x, 0.06, pan=-0.15)
# 9. time-lapse: a whoosh per day and a rattle of stones being laid
for k in range(4): fx.add(whoosh(0.45, 0.9), 17.5 + k * 0.71 + 0.2, 0.025, pan=-0.3 + 0.2 * k)
for x in np.arange(17.55, 20.3, 0.09): fx.add(stone_clack(rng.uniform(0.3, 0.7), rng.uniform(0.8, 1.2)), x + rng.uniform(-0.02, 0.02), 0.012, pan=rng.uniform(-0.4, 0.4))
# 10. before/after: a sheep in 2019
fx.add(baa(0.8, 0.7, 240), 20.6, 0.02, pan=-0.4)
# 11. medieval: the raven
fx.add(caw(1.0), 23.75, 0.05, pan=0.4); fx.add(caw(0.9, 0.32), 24.25, 0.04, pan=0.0); fx.add(caw(0.8, 0.3), 25.0, 0.03, pan=-0.4)
# 12-13. build2: a stone set high; the tower rising course by course
fx.add(scrape(0.4, 0.7), 26.5, 0.025, pan=-0.2); fx.add(stone_thud(0.9), 26.95, 0.1, pan=-0.2)
for x in np.arange(27.8, 28.65, 0.06): fx.add(stone_clack(rng.uniform(0.4, 0.8), rng.uniform(0.85, 1.15)), x, 0.018, pan=rng.uniform(-0.3, 0.3))
# 14. reality: evening birds
fx.add(blackbird(1.0, 3), 29.1, 0.018, pan=-0.5); fx.add(blackbird(0.8, 4), 30.5, 0.014, pan=0.5)
# 16. the council car: up the track on gravel, slowing to a stop; handbrake
ce_n = int(2.6 * SR); ce_t = tt(ce_n); ce_f = 32 - 8 * np.clip(ce_t / 1.8, 0, 1)
car_e = engine(2.6, ce_f, lp=650) * env_pts([(0, 0.4), (1.2, 1.0), (1.8, 0.8), (2.4, 0.3), (2.6, 0)], ce_n)
fx.add(np.stack([car_e * 0.8, car_e]), 35.1, 0.062)
grav = pebbles(2.0, 1.0, 260, 15) * env_pts([(0, 0.3), (1.0, 1.0), (1.85, 0.6), (2.0, 0)], int(2.0 * SR))
fx.add(grav, 35.2, 0.04, pan=0.3)
fx.add(click(1.0, 0.03, 600, 3000), 37.05, 0.04, pan=0.3)
# 17. the notice: paper, cable ties, a pen
fx.add(rustle(0.6, 1.0, 80, 1500, 8000, 17) * seg(int(0.6 * SR), 0.05, 0.2), 37.45, 0.025, pan=0.15)
fx.add(zip_tie(1.0), 38.3, 0.05, pan=0.15); fx.add(zip_tie(0.9, 0.24), 38.62, 0.04, pan=0.15)
for x in step_times(39.0, 39.7, 0.55, 0.62): fx.add(footstep(0.7), x, 0.03, pan=0.2)
fx.add(scribble(0.6, 1.0), 39.75, 0.012, pan=0.25)
# 18. the crowd: phone cameras
for i in [1, 3, 5, 8, 10, 11]:
    ft = 41 + ((i * 0.73) % 1) * 3.5; fx.add(shutter(0.9), ft, 0.1, pan=rng.uniform(-0.5, 0.5))
# overlay: carved stone blocks, parchment captions and cards, the seal, the stamp, the wipe, the end card
EV = json.load(open('events.json'))
for kind, at in EV:
    if kind == 'clack': fx.add(stone_clack(rng.uniform(0.6, 0.9), rng.uniform(0.9, 1.15)), at, 0.02, pan=rng.uniform(-0.2, 0.2))
    elif kind == 'tumble':
        for k in range(6): fx.add(stone_clack(rng.uniform(0.3, 0.6), rng.uniform(0.7, 0.9)), at + 0.1 + k * 0.04 + rng.uniform(0, 0.03), 0.012, pan=rng.uniform(-0.3, 0.3))
    elif kind == 'card': fx.add(paper(0.6, 0.18), at, 0.006)
    elif kind == 'paper': fx.add(paper(1.0, 0.32), at - 0.05, 0.05, pan=0.25)
    elif kind == 'seal': fx.add(seal_press(1.0), at, 0.07, pan=0.25)
    elif kind == 'stamp': fx.add(stamp_thud(1.0), at, 0.08, pan=0.2)
    elif kind == 'hdr': fx.add(whoosh(0.35), at - 0.18, 0.02)
    elif kind == 'wipe': fx.add(whoosh(1.5, 1.0), at - 0.1, 0.035)
    elif kind == 'end': fx.add(paper(0.8, 0.4), at - 0.1, 0.03)
fx.y = reverb(fx.y, 1.0, 0.1, seed=7)

# ================= AMBIENCE (per scene, crossfaded at the cuts) =================
amb = np.zeros((2, N)); t_all = tt(N); F = 0.3
def span_env(a, b, v=1.0):
    p = [(a, v)] if a <= 0 else [(a, 0), (a + F, v)]
    p += [(b, v), (b + F, 0)] if b < DUR else [(DUR, v)]
    return env_pts(p)
def bed(x_st, spans, gain): amb[:] += x_st * sum(span_env(*sp) for sp in spans) * gain
wind = np.stack([norm(filt(nz(N), 120, 2000)), norm(filt(nz(N), 120, 2000))]) * (0.65 + 0.35 * np.sin(2 * np.pi * 0.19 * t_all) * np.sin(2 * np.pi * 0.06 * t_all + 1))
bed(wind, [(0, 2.72, 1.0), (2.72, 4.0, 0.6), (4.0, 8.0, 0.8), (8.0, 11.6, 0.5), (11.6, 17.5, 0.7), (17.5, 20.35, 0.5), (20.35, 23.0, 0.7), (23.0, 25.6, 1.1), (25.6, 31.5, 0.7), (31.5, 35.2, 1.2), (35.2, 40.4, 0.9), (40.4, 45.1, 0.6), (45.1, DUR, 0.5)], 0.03)
larks = np.zeros((2, N))
for k, x in enumerate(np.arange(0.3, DUR - 1.5, 1.7)):
    l = lark(1.0, 1.3, 50 + k); i = int(x * SR); larks[:, i:i + len(l)] += pan_st(l, -0.6 if k % 2 else 0.5)
bed(larks, [(0, 17.5, 0.8), (20.35, 23.0, 0.8), (25.6, 28.75, 0.6)], 0.01)
crowd = np.stack([murmur(DUR, 1.0, 3, 8), murmur(DUR, 1.0, 4, 8)])
bed(crowd, [(40.4, 45.1, 1.0)], 0.05)
crk = np.stack([crickets(DUR, 1.0, 2, 4400), crickets(DUR, 1.0, 3, 4700)])
bed(crk, [(45.1, DUR, 1.0)], 0.006)
fire = np.stack([crackle(DUR, 1.0, 22, 12), crackle(DUR, 1.0, 20, 13)])
bed(fire, [(45.1, DUR, 1.0)], 0.012)
evb = np.zeros((2, N))
for k, x in enumerate([45.6, 47.4, 49.6]):
    b = blackbird(1.0, 10 + k); i = int(x * SR); evb[:, i:i + len(b)] += pan_st(b, [-0.6, 0.5, -0.2][k])
bed(evb, [(45.1, DUR, 1.0)], 0.012)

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
fo = int(0.6 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
sc = 0.89 / pk
np.savez('stems.npz', music=(music * music_g * (1 - 0.38 * duckv) * sc).astype(np.float32), fx=(fx.y * sc).astype(np.float32), amb=(amb * sc).astype(np.float32), voice=(voice * 0.95 * sc).astype(np.float32))
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')

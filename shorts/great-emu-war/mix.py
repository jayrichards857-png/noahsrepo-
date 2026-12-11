# The Great Emu War: original score + sound effects + ambience, mixed under the narration.
# Everything here is synthesized from scratch with numpy (no samples). Output: mix.wav (stereo, 44.1 kHz).
import numpy as np, json, subprocess, sys

SR = 44100
DUR = 47.8
N = int(DUR * SR)
rng = np.random.default_rng(1932)

def load(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

# ---------------- DSP helpers ----------------
def tt(n): return np.arange(n) / SR
def nz(n): return rng.standard_normal(n)
def filt(x, lo=None, hi=None, order=4):
    """zero-phase band filter in the frequency domain (Butterworth-shaped magnitude)"""
    n = len(x); m = 1 << int(np.ceil(np.log2(n + 1)))
    X = np.fft.rfft(x, m); f = np.fft.rfftfreq(m, 1 / SR); g = np.ones_like(f)
    if hi: g /= np.sqrt(1 + (f / hi) ** (2 * order))
    if lo: g *= 1 - 1 / np.sqrt(1 + (f / lo) ** (2 * order))
    return np.fft.irfft(X * g, m)[:n]
def norm(x, p=1.0): return x * (p / (np.abs(x).max() + 1e-9))
def adsr(n, a=0.005, d=0.1, s=0.0, r=0.05):
    t = tt(n); e = np.minimum(1, t / max(a, 1e-4)); dec = s + (1 - s) * np.exp(-np.maximum(0, t - a) / max(d, 1e-4))
    e = e * dec; rel = int(r * SR)
    if rel > 0 and rel < n: e[-rel:] *= np.linspace(1, 0, rel)
    return e
def pan_st(x, p):  # p in [-1, 1]
    th = (p + 1) * np.pi / 4; return np.stack([x * np.cos(th), x * np.sin(th)])
class Bus:
    def __init__(s): s.y = np.zeros((2, N))
    def add(s, x, at, gain=1.0, pan=0.0):
        i = int(round(at * SR))
        if i >= N: return
        if i < 0: x = x[-i:] if x.ndim == 1 else x[:, -i:]; i = 0
        st = pan_st(x, pan) if x.ndim == 1 else x
        L = min(st.shape[1], N - i); s.y[:, i:i + L] += gain * st[:, :L]
def reverb(y, length=1.1, mix=0.18, seed=3):
    r = np.random.default_rng(seed); n = int(length * SR); t = tt(n)
    out = np.zeros_like(y)
    for c in range(2):
        ir = r.standard_normal(n) * np.exp(-t * 6.5 / length); ir = filt(ir, 200, 6000); ir[:int(0.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum())
        m = 1 << int(np.ceil(np.log2(y.shape[1] + n)))
        out[c] = np.fft.irfft(np.fft.rfft(y[c], m) * np.fft.rfft(ir, m), m)[:y.shape[1]]
    return y + mix * out

# ---------------- instruments ----------------
def midi(m): return 440.0 * 2 ** ((m - 69) / 12)
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
def hz(name):  # 'F#4'
    return midi(12 * (int(name[-1]) + 1) + NOTE[name[:-1]])
def pluck(f, dur=0.9, bright=0.55, decay=0.996):
    n = int(dur * SR); P = max(2, int(round(SR / f))); y = np.zeros(n + P + 1)
    burst = filt(nz(P + 1), None, 1500 + 6000 * bright, 2); y[:P + 1] = burst / (np.abs(burst).max() + 1e-9)
    s = P + 1
    while s < len(y):
        e = min(s + P, len(y)); k = e - s
        y[s:e] = decay * 0.5 * (y[s - P:s - P + k] + y[s - P - 1:s - P - 1 + k]); s = e
    y = y[:n] * adsr(n, 0.002, dur * 0.6, 0, 0.04)
    return filt(y, 80, None, 2)
def tuba(f, dur=0.5, vel=1.0):
    n = int(dur * SR); t = tt(n); vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    x = np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph) + 0.12 * np.sin(4 * ph)
    x = np.tanh(1.6 * x) * adsr(n, 0.025, 0.35, 0.35, 0.08)
    return vel * filt(x, 30, 900, 2)
def glock(f, dur=1.4, vel=1.0):
    n = int(dur * SR); t = tt(n)
    x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for m, a, d in [(1, 1, 2.4), (2.76, 0.35, 5), (5.4, 0.16, 9), (8.93, 0.06, 14)])
    return vel * x * np.minimum(1, t / 0.0015)
def snare(vel=1.0):
    n = int(0.28 * SR); t = tt(n)
    x = filt(nz(n), 1600, 9000) * np.exp(-t * 20) * 0.9 + 0.6 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 32)
    return vel * norm(x)
def bassdrum(vel=1.0):
    n = int(0.6 * SR); t = tt(n); f = 48 + 40 * np.exp(-t * 18)
    return vel * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) * np.minimum(1, t / 0.003)
def tom(vel=1.0, f0=105):
    n = int(0.4 * SR); t = tt(n); f = f0 * 0.75 + f0 * 0.35 * np.exp(-t * 14)
    return vel * (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) + 0.15 * filt(nz(n), 300, 2000) * np.exp(-t * 30))
def cymbal(dur=2.0, vel=1.0):
    n = int(dur * SR); t = tt(n)
    return vel * norm(filt(nz(n), 4500, 14000)) * np.exp(-t * 2.2) * np.minimum(1, t / 0.002)
def stab(notes, dur=0.45, vel=1.0):  # soft brass-like chord hit
    n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for nm in notes:
        f = hz(nm)
        for det in (-0.004, 0.004): x += 2 * ((f * (1 + det) * t) % 1) - 1
    x = filt(x, 90, 2200, 2) * adsr(n, 0.012, 0.18, 0.25, 0.1)
    return vel * norm(x)
def drone(f, dur, vel=1.0):
    n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for det in (-0.006, 0, 0.005): x += 2 * ((f * (1 + det) * t) % 1) - 1
    x = filt(x, 30, 420, 2) * (1 + 0.25 * np.sin(2 * np.pi * 0.7 * t))
    return vel * norm(x)

# ---------------- score ----------------
mus = Bus()
BPM = 100; BEAT = 60 / BPM; BAR = 4 * BEAT; T0 = 1.08           # first downbeat lands on the title stamp
CH = {'D': ['D3', 'F#3', 'A3'], 'Bm': ['B2', 'D3', 'F#3'], 'G': ['G2', 'B2', 'D3'], 'A': ['A2', 'C#3', 'E3'], 'A7': ['A2', 'C#3', 'G3'],
      'Em': ['E3', 'G3', 'B3'], 'F#': ['F#2', 'A#2', 'C#3']}
BASS = {'D': ('D2', 'A1'), 'Bm': ('B1', 'F#2'), 'G': ('G1', 'D2'), 'A': ('A1', 'E2'), 'A7': ('A1', 'E2'), 'Em': ('E2', 'B1'), 'F#': ('F#1', 'C#2')}
MEL = {  # original glockenspiel tune, (note, beats) per chord bar
    'D': [('F#5', 1), ('A5', .5), ('F#5', .5), ('D5', 1), ('A4', 1)],
    'Bm': [('B4', 1), ('D5', .5), ('B4', .5), ('F#4', 2)],
    'G': [('G4', .5), ('A4', .5), ('B4', .5), ('D5', .5), ('G5', 1), ('D5', 1)],
    'A': [('E5', 1), ('C#5', 1), ('A4', 1), (None, 1)],
}
SN = [0.9, 0, 0.3, 0, 0.65, 0, 0.3, 0.25, 0.85, 0, 0.3, 0, 0.65, 0.25, 0.4, 0.55]   # march snare, 16ths
def chord_pluck(name, at, vel=0.5, spread=0.012, dur=0.7, oct=0):
    for j, nm in enumerate(CH[name]):
        f = hz(nm) * 2 ** oct
        mus.add(pluck(f, dur), at + j * spread, vel * 0.33, pan=(-0.35, 0.1, 0.4)[j])
def march_bar(k, ch, at, drums=1.0, melody=1.0, plucks=1.0, bass=1.0, toms=0.0, mel=None):
    b1, b2 = BASS[ch]
    if bass: mus.add(tuba(hz(b1), 0.5), at, 0.5 * bass, pan=-0.1); mus.add(tuba(hz(b2), 0.5), at + 2 * BEAT, 0.42 * bass, pan=-0.1)
    if plucks:
        for b in (1, 3): chord_pluck(ch, at + b * BEAT, 0.55 * plucks)
        chord_pluck(ch, at + 3.5 * BEAT, 0.25 * plucks, dur=0.4)
    if drums:
        for i, v in enumerate(SN):
            if v: mus.add(snare(v), at + i * BEAT / 4, 0.16 * drums, pan=0.2)
        mus.add(bassdrum(), at, 0.35 * drums); mus.add(bassdrum(0.7), at + 2 * BEAT, 0.35 * drums)
    if toms:
        for b in range(8): mus.add(tom(0.6 + 0.4 * (b % 2 == 0), 95 + 18 * (b % 3)), at + b * BEAT / 2, 0.22 * toms, pan=-0.3 + 0.2 * (b % 3))
    if melody:
        x = at
        for nm, d in (mel or MEL.get(ch, MEL['D'])):
            if nm: mus.add(glock(hz(nm), 1.2), x, 0.2 * melody, pan=0.3)
            x += d * BEAT
LOOP = ['D', 'Bm', 'G', 'A']
# intro: snare roll swelling into the downbeat (and the title stamp)
for i in range(int((T0 - 0.15) / 0.045)): mus.add(snare(0.25 + 0.75 * (i * 0.045 / T0) ** 2), 0.15 + i * 0.045, 0.09, pan=0.2)
mus.add(cymbal(2.4), T0, 0.08)
# bars 0..8: the story so far (the narration starts at once, so the band stays light)
for k in range(0, 9):
    at = T0 + k * BAR; ch = LOOP[k % 4]
    stampede = 1.0 if 4 <= k <= 5 else 0.0
    march_bar(k, ch, at, drums=0.55 if k < 4 else (0.9 if k < 6 else 0.7), melody=1.0 if k not in (6, 7) else 0.0,
              plucks=1.0, bass=1.0, toms=stampede)
# office (22.15 - 26.3): drums out, ticking plucks, a roll into the stamp
for i, at in enumerate(np.arange(22.08, 25.4, BEAT / 2)):
    ch = 'Bm' if at < 23.28 else ('G' if at < 24.48 else 'A')
    mus.add(pluck(hz(CH[ch][i % 3]) * 2, 0.35, 0.3), at, 0.16, pan=(-0.3, 0.3)[i % 2])
    if i % 4 == 0: mus.add(tuba(hz(BASS[ch][0]), 0.4), at, 0.28)
for i in range(int(0.62 / 0.04)): mus.add(snare(0.2 + 0.8 * (i / 15) ** 2), 25.0 + i * 0.04, 0.1, pan=0.2)
mus.add(stab(['D4', 'F#4', 'A4', 'D5'], 0.6), 25.62, 0.32); mus.add(bassdrum(), 25.62, 0.45); mus.add(cymbal(2.0), 25.62, 0.09)
# soldiers arrive (26.28 - 28.3): the full band, proudly
for k, (ch, at) in enumerate([('D', 26.28), ('A', 27.48)]):
    march_bar(k, ch, at, drums=1.0, melody=1.0, plucks=1.0, bass=1.0)
    mus.add(stab([n.replace('2', '3').replace('3', '4') for n in CH[ch]], 0.35), at, 0.12)
# tension (28.3 - 31.15): a low drone and a ticking pizzicato that speeds up
mus.add(drone(hz('D2'), 2.95) * np.linspace(0.3, 1, int(2.95 * SR)), 28.25, 0.2)
mus.add(drone(hz('A2'), 2.95) * np.linspace(0.2, 1, int(2.95 * SR)), 28.25, 0.12)
x = 28.4; g = 0.45
while x < 31.05:
    mus.add(pluck(hz('A4'), 0.25, 0.25), x, 0.12 + 0.12 * (x - 28.4) / 2.6, pan=0.15); x += g; g = max(0.16, g * 0.9)
# 31.15 - 32.5: the band stops for the gun. Then the chase: faster, busier
CB = 60 / 132
for k, (ch, at) in enumerate([('D', 32.55), ('G', 32.55 + 4 * CB), ('A', 32.55 + 8 * CB)]):
    for e in range(8):
        tone = CH[ch][[0, 1, 2, 1][e % 4]]
        mus.add(pluck(hz(tone) * 2, 0.3, 0.6), at + e * CB / 2, 0.2, pan=(-0.25, 0.25)[e % 2])
    mus.add(tuba(hz(BASS[ch][0]), 0.3), at, 0.45); mus.add(tuba(hz(BASS[ch][1]), 0.3), at + CB, 0.38)
    mus.add(tuba(hz(BASS[ch][0]), 0.3), at + 2 * CB, 0.42); mus.add(tuba(hz(BASS[ch][1]), 0.3), at + 3 * CB, 0.38)
    for i in range(16): mus.add(snare(0.35 + 0.4 * (i % 4 == 0)), at + i * CB / 4, 0.12, pan=0.2)
    mus.add(bassdrum(), at, 0.35); mus.add(bassdrum(0.8), at + 2 * CB, 0.3)
    run = ['D5', 'E5', 'F#5', 'G5', 'A5', 'B5', 'C#6', 'D6'] if k != 1 else ['D6', 'B5', 'G5', 'D5', 'B4', 'G4', 'B4', 'D5']
    for j, nm in enumerate(run): mus.add(glock(hz(nm), 0.6), at + 2 * CB + j * CB / 4, 0.12, pan=0.35)
mus.add(cymbal(1.2), 32.55 + 12 * CB, 0.07)
# deflation (37.45 - 41.0): a sagging bass line and a few falling notes
for i, (b, ch) in enumerate([('D2', 'D'), ('C#2', 'A'), ('C2', 'G'), ('B1', 'Bm')]):
    at = 37.5 + i * 0.85
    mus.add(tuba(hz(b), 0.95, 0.9), at, 0.4)
    chord_pluck(ch, at + 0.42, 0.32, dur=0.9)
for i, nm in enumerate(['A5', 'F#5', 'E5', 'D5']): mus.add(glock(hz(nm), 1.4), 37.8 + i * 0.85, 0.1, pan=0.3)
mus.add(tuba(hz('A#1'), 1.4, 0.9) * np.linspace(1, 0.4, int(1.4 * SR)), 40.9, 0.42)   # lands with the CALLED OFF stamp
mus.add(bassdrum(), 40.96, 0.4)
# outro (41.88 - 47.8): the tune comes back, softly, and resolves on "history"
march_bar(0, 'D', 41.88, drums=0.4, melody=0.9, plucks=0.9, bass=0.9)
OUT_G = [('G4', .5), ('B4', .5), ('D5', 1)]; OUT_A = [('E5', .5), ('C#5', .5), ('A4', 1)]
for ch, at, mel in [('G', 44.28, OUT_G), ('A7', 44.28 + 2 * BEAT, OUT_A)]:
    b1, b2 = BASS[ch]; mus.add(tuba(hz(b1), 0.5), at, 0.45); mus.add(tuba(hz(b2), 0.5), at + BEAT, 0.38)
    chord_pluck(ch, at + BEAT * 0.5, 0.5); chord_pluck(ch, at + BEAT * 1.5, 0.4)
    x = at
    for nm, d in mel: mus.add(glock(hz(nm), 1.2), x, 0.18, pan=0.3); x += d * BEAT
    for i in range(8): mus.add(snare(0.3 + 0.2 * (i % 4 == 0)), at + i * BEAT / 4, 0.1 * 0.6, pan=0.2)
for i in range(int(0.5 / 0.04)): mus.add(snare(0.2 + 0.8 * (i / 12) ** 2), 46.18 + i * 0.04, 0.09, pan=0.2)
FIN = 46.68
mus.add(stab(['D4', 'F#4', 'A4', 'D5'], 1.1), FIN, 0.3); mus.add(tuba(hz('D2'), 1.1), FIN, 0.55); mus.add(bassdrum(), FIN, 0.45)
mus.add(cymbal(2.0), FIN, 0.1)
for j, nm in enumerate(['D5', 'F#5', 'A5', 'D6']): mus.add(glock(hz(nm), 1.4), FIN + 0.06 * j, 0.16, pan=0.3)
chord_pluck('D', FIN, 0.6, dur=1.1)
music = reverb(mus.y, 1.2, 0.22)

# ---------------- sound effects ----------------
fx = Bus()
def click(vel=1.0, deep=0.0):
    n = int(0.05 * SR); t = tt(n)
    x = filt(nz(n), 1800, 7000) * np.exp(-t * 260) + (0.5 + deep) * np.sin(2 * np.pi * (140 + 60 * rng.random()) * t) * np.exp(-t * 90)
    return vel * norm(x)
def ding():
    n = int(1.6 * SR); t = tt(n)
    return sum(a * np.sin(2 * np.pi * 2093 * m * t) * np.exp(-t * d) for m, a, d in [(1, 1, 2.2), (2.71, 0.3, 5), (5.1, 0.12, 9)])
def thud(size=1.0):
    n = int(0.7 * SR); t = tt(n); f = 55 + 60 * np.exp(-t * 30)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (10 / size))
    slap = filt(nz(n), 300, 3500) * np.exp(-t * 55)
    knock = np.sin(2 * np.pi * 420 * t) * np.exp(-t * 45) * 0.3
    return norm(body + 0.7 * slap + knock)
def flip():
    n = int(0.22 * SR); t = tt(n)
    e = np.exp(-((t - 0.04) / 0.018) ** 2) + 0.7 * np.exp(-((t - 0.11) / 0.03) ** 2)
    return norm(filt(nz(n), 900, 5000) * e)
def whoosh(dur=0.5):
    n = int(dur * SR); t = tt(n); out = np.zeros(n)
    for j, (lo, hi) in enumerate([(150, 500), (400, 1300), (1100, 3500), (3000, 8000)]):
        c = (0.35 + 0.15 * j) * dur; out += filt(nz(n), lo, hi) * np.exp(-((t - c) / (0.22 * dur)) ** 2) * (1 - 0.18 * j)
    return norm(out)
def emu_drum(pulses=6, gap=0.13, f0=72):
    n = int((pulses * gap + 0.5) * SR); x = np.zeros(n)
    for p in range(pulses):
        m = int(0.32 * SR); t = tt(m); f = f0 * (1 + 0.15 * np.exp(-t * 20)) * (1 - 0.02 * p)
        s = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.35 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 11) * np.minimum(1, t / 0.01)
        i = int(p * gap * SR); x[i:i + m] += s * (0.7 + 0.3 * rng.random())
    return norm(filt(x, 35, 600))
def grunt(dur=0.35, f0=95):
    n = int(dur * SR); t = tt(n); buzz = (np.sin(2 * np.pi * f0 * t) > 0.6).astype(float)
    x = filt(buzz + 0.6 * nz(n), 60, 650) * np.sin(np.pi * t / dur) ** 1.5
    return norm(x)
def footstep(vel=1.0, low=1.0):
    n = int(0.14 * SR); t = tt(n)
    return vel * norm(filt(nz(n), 40, 300 + 500 * (1 - low)) * np.exp(-t * 38) + 0.5 * np.sin(2 * np.pi * 60 * t) * np.exp(-t * 30))
def gunshot():
    n = int(0.42 * SR); t = tt(n)
    crack = filt(nz(n), 900, 12000) * np.exp(-t * 160)
    boom = np.sin(2 * np.pi * np.cumsum(70 + 80 * np.exp(-t * 60)) / SR) * np.exp(-t * 22)
    clack = filt(nz(n), 1500, 3200) * np.exp(-np.maximum(0, t - 0.025) * 140) * (t > 0.025)
    tail = filt(nz(n), 150, 1500) * np.exp(-t * 9) * 0.25
    return norm(1.0 * crack + 0.9 * boom + 0.35 * clack + tail)
def metal(partials, dur=0.6, decay=9.0):
    n = int(dur * SR); t = tt(n)
    return norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * decay * (1 + i * 0.6)) for i, (f, a) in enumerate(partials)) + 0.3 * filt(nz(n), 2000, 9000) * np.exp(-t * 120))
def tink(): return metal([(4600 + 900 * rng.random(), 1), (7300, 0.5), (9800, 0.25)], 0.25, 30)
def engine(t0, t1, rpm_fn, vol_fn, rough=0.0):
    """1930s four-cylinder: firing pulses at rpm/30 per second through a boxy exhaust resonance"""
    n = int((t1 - t0) * SR); t = tt(n) + t0
    rpm = rpm_fn(t); fire = rpm / 30.0
    ph = np.cumsum(fire) / SR; pulse = np.exp(-((ph % 1) * 9.0)) * (1 + 0.25 * np.sin(2 * np.pi * ph * 0.5))
    x = filt(pulse - pulse.mean(), 25, 900) + 0.25 * filt(nz(n), 40, 400) * (0.6 + 0.4 * (ph % 1 < 0.3))
    if rough: x += rough * filt(nz(n), 1500, 6000) * (rng.random(n) < 0.002).astype(float).cumsum() % 2 * 0.05
    return norm(x) * vol_fn(t)
def squeal(dur=0.35):
    n = int(dur * SR); t = tt(n); f = 2300 + 120 * np.sin(2 * np.pi * 13 * t) - 300 * t / dur
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * t / dur) ** 0.6

# typewriter (header and title type themselves; caption typing is a whisper under the voice)
EV = json.load(open('events.json'))
for kind, at in EV:
    if kind == 'key': fx.add(click(0.8 + 0.2 * rng.random()), at, 0.11, pan=rng.uniform(-0.2, 0.2))
    elif kind == 'keyL': fx.add(click(1.0, 0.4), at, 0.17, pan=rng.uniform(-0.15, 0.15))
    elif kind == 'keySoft': fx.add(click(0.7 + 0.3 * rng.random()), at, 0.035, pan=rng.uniform(-0.3, 0.3))
    elif kind == 'stamp': fx.add(thud(0.9), at, 0.5)
    elif kind == 'stampBig': fx.add(thud(1.3), at, 0.6); fx.add(whoosh(0.18), at - 0.16, 0.12)
    elif kind == 'flip': fx.add(flip(), at, 0.3)
HEADERS = [(1.15, 'WESTERN AUSTRALIA', 'A TRUE STORY'), (8.45, 'CAMPION, WESTERN AUSTRALIA', '1932'), (22.15, 'OFFICE OF THE', 'MINISTER FOR DEFENCE'),
           (26.3, 'CAMPION, WESTERN AUSTRALIA', '2 NOVEMBER 1932'), (37.45, 'CAMPION, WESTERN AUSTRALIA', '10 DECEMBER 1932')]
for t0, a, b in HEADERS:
    st = t0 + (0 if t0 == 1.15 else 0.05); fx.add(ding(), st + (len(a) + len(b)) / 30 + 0.05, 0.05, pan=0.3)
# odometer ticks while the counter rolls
for a, b, rate in [(10.8, 14.9, 22), (31.15, 32.27, 14), (34.25, 37.3, 18), (37.5, 40.9, 16)]:
    for x in np.arange(a, b, 1 / rate): fx.add(click(0.5), x + rng.uniform(-0.01, 0.01), 0.028, pan=-0.5)
# whooshes on the big cuts
for at in [10.55, 22.05, 26.2, 34.05, 41.65]: fx.add(whoosh(0.45), at - 0.2, 0.09)
# emus: drumming as they rise from the wheat, a curious grunt, the outro stare
fx.add(emu_drum(7, 0.12, 70), 2.85, 0.35, pan=-0.2); fx.add(emu_drum(5, 0.14, 64), 3.25, 0.25, pan=0.3)
fx.add(grunt(0.3, 90), 5.72, 0.3, pan=0.4); fx.add(emu_drum(4, 0.13, 76), 7.0, 0.2, pan=0.4)
for i, at in enumerate(np.arange(4.3, 5.15, 0.22)): fx.add(footstep(0.6), at, 0.18, pan=0.5)
fx.add(grunt(0.28, 100), 43.72, 0.28, pan=0.4); fx.add(emu_drum(6, 0.12, 68), 44.6, 0.18, pan=-0.3); fx.add(grunt(0.22, 110), 47.02, 0.25, pan=0.4)
# the stampede: thousands of feet
for at in np.arange(10.62, 15.3, 1 / 70):
    near = 10.62 < at < 12.75; v = (0.35 + 0.65 * ((at - 10.62) / 2.1)) if near else 0.45
    fx.add(footstep(rng.uniform(0.4, 1.0) * v, 0.7), at + rng.uniform(0, 0.012), 0.09 if near else 0.06, pan=rng.uniform(-0.7, 0.7))
rum = filt(nz(int(4.8 * SR)), 25, 140); rum = norm(rum) * np.minimum(1, tt(len(rum)) / 0.4) * np.minimum(1, (4.8 - tt(len(rum))) / 0.5)
fx.add(rum, 10.55, 0.2)
# crop raiders: pecking and rustling in the wheat
for at in np.arange(17.2, 18.9, 0.09): fx.add(filt(nz(int(0.08 * SR)), 2500, 9000) * np.exp(-tt(int(0.08 * SR)) * 40), at + rng.uniform(0, 0.05), 0.04, pan=rng.uniform(-0.5, 0.5))
# the fence: wire creaks under the emu's chest, twangs and snaps
cr_n = int(0.3 * SR); ct = tt(cr_n); cf = 760 - 260 * ct / 0.3
creak = np.sin(2 * np.pi * np.cumsum(cf) / SR) * (0.5 + 0.5 * (np.sin(2 * np.pi * 37 * ct) > 0.2)) * np.sin(np.pi * ct / 0.3)
fx.add(filt(creak, 300, 3000), 19.5, 0.14)
SNAP = 19.78
fx.add(metal([(1250, 1), (2930, 0.6), (5100, 0.35)], 1.2, 3.2), SNAP, 0.17, pan=0.1)
twn = int(1.0 * SR); tw_t = tt(twn); fx.add(norm(np.sin(2 * np.pi * np.cumsum(190 - 60 * tw_t) / SR) * np.exp(-tw_t * 4)), SNAP, 0.16, pan=-0.2)
fx.add(filt(nz(int(0.06 * SR)), 800, 9000) * np.exp(-tt(int(0.06 * SR)) * 90), SNAP, 0.25)
fx.add(metal([(620, 1), (1490, 0.4)], 0.6, 6), 19.95, 0.08, pan=0.4)                      # post wobble
for at in np.arange(18.9, 20.5, 0.27): fx.add(footstep(0.7), at, 0.12, pan=0.1)
# the farmers' despair: footsteps of emus wandering down the road
for at in np.arange(20.6, 22.1, 0.31): fx.add(footstep(0.5), at, 0.08, pan=-0.3)
# office: a clock and quiet room tone
for at in np.arange(22.2, 26.3, 1.0): fx.add(click(0.4), at, 0.03, pan=0.6)
fx.add(whoosh(0.25), 25.4, 0.08)     # the arm comes down
# the truck
def arrive_rpm(t): return np.where(t < 27.7, 1500 - 500 * (t - 26.1) / 1.6, 750)
def arrive_vol(t): return np.minimum(1, (t - 26.05) / 0.4) * np.where(t < 28.1, 0.6 + 0.4 * (t - 26.05) / 2.05, 1 - 0.55 * np.minimum(1, (t - 28.1) / 0.3)) * np.minimum(1, np.maximum(0, (28.55 - t) / 0.2))
fx.add(engine(26.05, 28.55, arrive_rpm, arrive_vol), 26.05, 0.24)
fx.add(squeal(0.32), 27.85, 0.07, pan=-0.2); fx.add(thud(0.6), 28.1, 0.12)
def chase_rpm(t): return 2100 + 250 * np.sin(2 * np.pi * 0.6 * t) + 120 * np.sin(2 * np.pi * 3.1 * t)
fx.add(engine(34.05, 37.5, chase_rpm, lambda t: np.minimum(1, (t - 34.05) / 0.25) * np.minimum(1, (37.5 - t) / 0.12) * (0.8 + 0.2 * np.sin(2 * np.pi * 6.1 * t))), 34.05, 0.3)
for at in np.arange(34.2, 37.4, 0.21): fx.add(metal([(310 + 90 * rng.random(), 1), (870, 0.5)], 0.18, 25), at + rng.uniform(0, 0.08), 0.05, pan=rng.uniform(-0.4, 0.4))   # rattling tray
fx.add(engine(37.45, 39.7, lambda t: 720 + 0 * t, lambda t: 0.55 * np.minimum(1, (t - 37.45) / 0.15)), 37.45, 0.16)
fx.add(engine(39.6, 41.75, lambda t: 800 + 900 * np.minimum(1, (t - 39.6) / 1.2), lambda t: np.minimum(1, (t - 39.6) / 0.1) * np.maximum(0.15, 1 - (t - 39.6) / 2.2)), 39.6, 0.24)
# Lewis gun: two bursts at the dam, a jam and a smack; two wild bursts from the moving truck
SHOTS = [s for s in np.arange(31.15, 31.75, 1 / 9.5)] + [s for s in np.arange(31.85, 32.27, 1 / 9.5)]
for i, s in enumerate(SHOTS):
    fx.add(gunshot(), s, 0.45, pan=-0.1); fx.add(tink(), s + 0.33 + 0.05 * rng.random(), 0.05, pan=0.4)
    fx.add(footstep(0.6) * 0.6, s + 0.12, 0.05, pan=rng.uniform(-0.5, 0.5))                 # rounds thumping into the dirt
fx.add(metal([(420, 1), (1130, 0.6), (2430, 0.3)], 0.35, 14), 32.3, 0.3)                       # clunk: jammed
fx.add(thud(0.4), 32.45, 0.22); fx.add(metal([(610, 1), (1720, 0.4)], 0.3, 18), 32.45, 0.15)    # smack
for s in list(np.arange(34.55, 34.95, 1 / 9.5)) + list(np.arange(35.45, 35.75, 1 / 9.5)): fx.add(gunshot(), s, 0.3, pan=0.1)
# the scatter: a thunder of emu feet heading every which way
for at in np.arange(31.3, 34.2, 1 / 30): fx.add(footstep(rng.uniform(0.4, 1)), at + rng.uniform(0, 0.02), 0.07, pan=rng.uniform(-0.8, 0.8))
fx.add(grunt(0.3, 85), 31.35, 0.18, pan=-0.4); fx.add(grunt(0.25, 105), 31.6, 0.15, pan=0.5)
for at in np.arange(34.15, 37.4, 1 / 24): fx.add(footstep(rng.uniform(0.3, 0.8)), at, 0.05, pan=rng.uniform(-0.7, 0.7))
# a few emu heads turning as the truck leaves
fx.add(emu_drum(5, 0.13, 70), 40.1, 0.12, pan=-0.4)

# ---------------- ambience ----------------
amb = np.zeros((2, N))
wind = np.stack([filt(nz(N), 60, 900), filt(nz(N), 60, 900)]); wind /= np.abs(wind).max()
t_all = tt(N); swell = 0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t_all + 1) * np.sin(2 * np.pi * 0.047 * t_all)
outdoor = np.ones(N); i0, i1 = int(22.15 * SR), int(26.3 * SR); fade = int(0.3 * SR)
outdoor[i0:i1] = 0; outdoor[i0 - fade:i0] = np.linspace(1, 0, fade); outdoor[i1:i1 + fade] = np.linspace(0, 1, fade)
amb += wind * swell * outdoor * 0.065
room = filt(nz(N), 40, 300); room /= np.abs(room).max(); amb += np.stack([room, room]) * (1 - outdoor) * 0.03
def chirp(f0):
    n = int(0.09 * SR); t = tt(n); f = f0 + 0.35 * f0 * np.sin(np.pi * t / 0.09)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.09)
for c in [0.9, 6.2, 9.0, 16.8, 20.9, 28.6, 29.8, 42.6, 45.1]:
    p = rng.uniform(-0.8, 0.8)
    for j in range(3): b = pan_st(chirp(2900 + 700 * j) * 0.012, p); i = int((c + 0.1 * j) * SR); amb[:, i:i + b.shape[1]] += b

# ---------------- mix ----------------
voice = load('narration.mp3')[:N]; voice = np.pad(voice, (0, N - len(voice)))
# duck the music under the voice (fast attack, slow release) so it breathes in the pauses
hop = 441; fr = N // hop; rms = np.sqrt((voice[:fr * hop].reshape(fr, hop) ** 2).mean(1))
act = np.clip((20 * np.log10(rms + 1e-6) + 42) / 14, 0, 1); env = np.zeros(fr); y = 0
for i, a in enumerate(act): y += (0.5 if a > y else 0.04) * (a - y); env[i] = y
duck = 1 - 0.4 * np.interp(np.arange(N), np.arange(fr) * hop, env)
def lufs_like(x):  # rough loudness proxy: RMS of the active part, in dB
    m = x if x.ndim == 1 else x.mean(0); a = np.abs(m); return 20 * np.log10(np.sqrt((m[a > 1e-4] ** 2).mean()) + 1e-9)
v_db = lufs_like(voice); m_db = lufs_like(music); f_db = lufs_like(fx.y)
music_g = 10 ** ((v_db - 13 - m_db) / 20)      # music bed: about 13 dB under the voice, ~17 dB under while he talks
mix = np.stack([voice, voice]) * 0.95 + music * music_g * duck + fx.y * 1.0 + amb
# ending: let the last chord ring, then a short fade
fo = int(0.35 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo)
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {f_db:.1f} dB  peak before norm {pk:.2f}')
np.savez('stems.npz', music=(music * music_g * duck / pk * 0.89).astype(np.float32), fx=(fx.y / pk * 0.89).astype(np.float32), amb=(amb / pk * 0.89).astype(np.float32), voice=(voice * 0.95 / pk * 0.89).astype(np.float32))
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')

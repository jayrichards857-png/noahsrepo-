# ================= THE THEFT OF THE MONA LISA: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original. Colours: pizzicato strings, clarinet, bassoon, accordion and celesta for Paris; mandolin for Florence; strings,
# horn and harp for the return. One four-bar "smile" theme runs through it: a sly waltz in C minor for the theft, broken off at each
# reveal, turned into a train rhythm on the map, driven hard into the arrest, and resolved in C major once she is back on her wall.
HIP = 0.74
STR = lambda k: 2 * HIP * np.sin(0.48 * k)
def hsh(i, k=0):
    h = np.sin(i * 127.1 + k * 311.7 + 0.5) * 43758.5453; return h - np.floor(h)
def ease(k): k = np.clip(k, 0, 1); return k * k * (3 - 2 * k)
def walk_steps(t0, speed, stride, a, b, off=0.0):   # footfalls of a walker who started (phase 0) at t0
    out = []; n = 1
    while True:
        at = t0 + n * stride / speed + off; n += 1
        if at > b: break
        if at >= a: out.append(at)
    return out
def swish(vel=1.0, dur=0.22, seed=3):
    r = np.random.default_rng(seed); n = int(dur * SR); k = tt(n) / dur
    return vel * norm(filt(r.standard_normal(n), 600, 5000) * np.sin(np.pi * k) ** 2)
def glass(dur=1.6, vel=1.0, n_sh=70, seed=5):   # a big pane going: a bright burst, then shards ringing as they land
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    x = 1.0 * filt(r.standard_normal(n), 2200, 13000) * np.exp(-t * 16) + 0.6 * filt(r.standard_normal(n), 900, 5000) * np.exp(-t * 34)
    for _ in range(n_sh):
        at = min(dur - 0.13, r.gamma(2.2, 0.17)); m = int(0.12 * SR); i = int(at * SR); f = r.uniform(2400, 8200); tm = tt(m)
        x[i:i + m] += r.uniform(0.08, 0.4) * np.exp(-at * 0.8) * (np.sin(2 * np.pi * f * tm) + 0.5 * np.sin(2 * np.pi * f * 1.57 * tm)) * np.exp(-tm * r.uniform(35, 80))
    return vel * norm(x) * np.minimum(1, t / 0.0006)
def crunch_wood(vel=1.0, seed=6):   # coachwork against a shopfront: a deep thud, splintering, a metallic clang
    r = np.random.default_rng(seed); n = int(1.0 * SR); t = tt(n)
    x = 1.0 * np.sin(2 * np.pi * np.cumsum(62 * (1 + 1.3 * np.exp(-t * 24))) / SR) * np.exp(-t * 7) + 0.8 * filt(r.standard_normal(n), 150, 2200) * np.exp(-t * 15)
    for _ in range(16):
        m = int(r.uniform(0.008, 0.03) * SR); i = int(r.gamma(1.6, 0.05) * SR); x[i:i + m] += r.uniform(0.2, 0.7) * filt(r.standard_normal(m), 500, 5000) * np.exp(-tt(m) * 160)
    x += 0.22 * sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in [(412, 9), (683, 12), (1130, 16), (1810, 22)])
    return vel * norm(x) * np.minimum(1, t / 0.0008)
def thud(vel=1.0, seed=7, f0=130):   # goods falling onto boards
    r = np.random.default_rng(seed); n = int(0.25 * SR); t = tt(n)
    return vel * norm(np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.6 * np.exp(-t * 40))) / SR) * np.exp(-t * 30) + 0.5 * filt(r.standard_normal(n), 200, 2600) * np.exp(-t * 45))
def boot(vel=1.0, seed=8):   # a nailed boot on York stone
    r = np.random.default_rng(seed); n = int(0.14 * SR); t = tt(n)
    x = np.sin(2 * np.pi * 95 * t) * np.exp(-t * 48) + 0.7 * filt(r.standard_normal(n), 250, 3200) * np.exp(-t * 75); i = int(0.035 * SR); x[i:] += 0.35 * filt(r.standard_normal(n - i), 1800, 7000) * np.exp(-t[:n - i] * 120)
    return vel * norm(x)
def pen(dur, vel=1.0, seed=5):   # a steel nib on court paper, in strokes at the clerk's writing speed (7 rad/s)
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); g = np.abs(np.cos(7 * t)) ** 1.5 * (0.35 + 0.65 * (np.sin(2 * np.pi * 0.7 * t + 1) > -0.5))
    return vel * norm(filt(r.standard_normal(n), 2600, 8000) * filt(g, None, 60) * (0.7 + 0.3 * r.random(n)))
def bigben(f, dur=4.0, vel=1.0):   # a far-off church bell: the strike, the hum note, the minor-third tierce
    n = int(dur * SR); t = tt(n); x = sum(a * np.sin(2 * np.pi * f * m * t + k) * np.exp(-t * d) for k, (m, a, d) in enumerate([(0.5, 0.6, 0.7), (1, 1, 1.0), (1.19, 0.7, 1.4), (1.5, 0.4, 1.8), (2.0, 0.6, 2.2), (2.74, 0.25, 3.5), (3.0, 0.2, 4)]))
    return vel * norm(filt(x, 60, 2600)) * np.minimum(1, t / 0.006)
def room(dur, seed=20):   # a panelled court-room: low air, now and then a bench creaking
    r = np.random.default_rng(seed); n = int(dur * SR); return norm(filt(r.standard_normal(n), 50, 420) + 0.05 * filt(r.standard_normal(n), 1200, 3500))
def creak(dur=0.3, vel=1.0, f=300, seed=14):
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); p = np.zeros(n); at = 0.0
    while at < dur: p[int(at * SR)] = 1; at += 1 / (f * (0.7 + 0.6 * at / dur) * 0.12) * r.uniform(0.8, 1.2)
    return vel * norm(filt(p, 250, 3000) * np.sin(np.pi * t / dur))
def sparrow(vel=1.0, seed=1):
    r = np.random.default_rng(seed); n = int(0.5 * SR); x = np.zeros(n); at = 0.0
    for _ in range(r.integers(2, 5)):
        m = int(r.uniform(0.04, 0.07) * SR); tm = tt(m); f = r.uniform(3400, 4600) * (1 - 0.18 * np.sin(np.pi * tm / tm[-1])); i = int(at * SR)
        if i + m < n: x[i:i + m] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tm / tm[-1])
        at += r.uniform(0.09, 0.15)
    return vel * norm(x)
def clink(vel=1.0, seed=1):   # two pewter tankards meeting
    r = np.random.default_rng(seed); n = int(0.5 * SR); t = tt(n); x = sum(r.uniform(0.4, 1) * np.sin(2 * np.pi * f * r.uniform(0.98, 1.02) * t) * np.exp(-t * d) for f, d in [(1240, 16), (2110, 20), (3370, 26), (4890, 34)])
    return vel * norm(x + 0.5 * filt(r.standard_normal(n), 1200, 7000) * np.exp(-t * 120)) * np.minimum(1, t / 0.001)
def splash(vel=1.0, seed=2):
    r = np.random.default_rng(seed); n = int(0.45 * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 700, 6000) * np.exp(-t * 11) * np.minimum(1, t / 0.02))
def jingle(vel=1.0, seed=3):   # buckles, a sword hanger, armour plates
    r = np.random.default_rng(seed); n = int(0.22 * SR); t = tt(n); x = np.zeros(n)
    for k in range(5):
        i = int(r.uniform(0, 0.09) * SR); m = n - i; x[i:] += r.uniform(0.3, 1) * np.sin(2 * np.pi * r.uniform(2400, 6200) * t[:m]) * np.exp(-t[:m] * r.uniform(30, 60))
    return vel * norm(x)
def snowstep(vel=1.0, seed=4):   # a boot packing dry snow: a soft crunch with grain in it
    r = np.random.default_rng(seed); n = int(0.17 * SR); k = tt(n) / 0.17; g = filt((r.random(n) > 0.985).astype(float), None, 2500)
    return vel * norm(filt(r.standard_normal(n), 350, 3600) * (0.5 + 6 * np.abs(g)) * np.sin(np.pi * np.minimum(1, k * 1.15)) ** 1.5)
def hammer_nail(vel=1.0, seed=5):
    r = np.random.default_rng(seed); n = int(0.4 * SR); t = tt(n); x = np.sin(2 * np.pi * 2350 * t) * np.exp(-t * 38) * 0.6 + np.sin(2 * np.pi * 3710 * t) * np.exp(-t * 48) * 0.35 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * 0.9 + 0.7 * filt(r.standard_normal(n), 300, 5000) * np.exp(-t * 70)
    return vel * norm(x) * np.minimum(1, t / 0.001)
def honk(vel=1.0, seed=6, f=430):   # a goose
    r = np.random.default_rng(seed); d = r.uniform(0.16, 0.26); n = int(d * SR); t = tt(n); fr = f * (1 + 0.35 * np.sin(np.pi * t / d)) * r.uniform(0.9, 1.1); ph = np.cumsum(fr) / SR; x = 2 * (ph % 1) - 1
    return vel * norm(filt(x, 500, 2600)) * np.sin(np.pi * t / d) ** 0.7
def hoof(vel=1.0, seed=7):   # an iron shoe on cobbles
    r = np.random.default_rng(seed); n = int(0.14 * SR); t = tt(n); f = r.uniform(880, 1250); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 60) + 0.6 * np.sin(2 * np.pi * f * 1.9 * t) * np.exp(-t * 90) + 0.7 * filt(r.standard_normal(n), 300, 3500) * np.exp(-t * 80)) * np.minimum(1, t / 0.001)
def crowd(dur, vel=1.0, seed=8, up=1.0):   # many voices calling out: glottal buzz through moving vowels
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for k in range(26):
        f0 = r.uniform(120, 330) * up; a = r.uniform(-0.6, dur - 0.1); L = r.uniform(0.35, 1.1); e = np.clip((t - a) / 0.08, 0, 1) * np.clip((a + L - t) / 0.25, 0, 1)
        if e.max() <= 0: continue
        fr = f0 * (1 + 0.14 * np.sin(np.pi * np.clip((t - a) / L, 0, 1))) * (1 + 0.012 * np.sin(2 * np.pi * r.uniform(4, 7) * t)); s = 2 * ((np.cumsum(fr) / SR + r.uniform(0, 1)) % 1) - 1; F1, F2 = r.choice([(700, 1150), (520, 1700), (430, 900), (620, 1350)])
        x += (filt(s, F1 * 0.8, F1 * 1.25, 2) + 0.6 * filt(s, F2 * 0.85, F2 * 1.2, 2)) * e * r.uniform(0.3, 1)
    return vel * norm(x + 0.12 * np.abs(x).max() * filt(r.standard_normal(n), 400, 3000))
def bark(vel=1.0, seed=9):
    n = int(0.17 * SR); t = tt(n); fr = 420 * (1 + 0.6 * np.exp(-t * 30)) - 700 * t; x = 2 * ((np.cumsum(fr) / SR) % 1) - 1; return vel * norm(filt(x, 350, 2200) + 0.3 * filt(np.random.default_rng(seed).standard_normal(n), 500, 3000)) * np.sin(np.pi * t / 0.17) ** 0.6
def wind(dur, vel=1.0, seed=10, f=520):
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = filt(r.standard_normal(n), 120, 900) + 0.5 * filt(r.standard_normal(n), f * 0.92, f * 1.08, 2) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * t + seed)); return vel * norm(x) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.45 * t + seed * 2))

def chuff(vel=1.0, seed=1):   # one exhaust beat of a steam engine
    r = np.random.default_rng(seed); n = int(0.2 * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 180, 2600) * np.exp(-t * 19) * np.minimum(1, t / 0.012) + 0.5 * np.sin(2 * np.pi * 70 * t) * np.exp(-t * 26))
def steam_whistle(dur=0.9, vel=1.0):   # a far French locomotive: three close pipes and breath
    n = int(dur * SR); t = tt(n); g = 1 - 0.05 * np.exp(-t * 14); x = sum(a * np.sin(2 * np.pi * np.cumsum(f * g * (1 + 0.004 * np.sin(2 * np.pi * 6 * t))) / SR) for f, a in [(988, 1), (1175, 0.8), (1480, 0.5)]) + 0.25 * filt(np.random.default_rng(2).standard_normal(n), 900, 4500)
    return vel * norm(x) * np.clip(t / 0.06, 0, 1) * np.clip((dur - t) / 0.3, 0, 1)
def rain(dur, vel=1.0, seed=21):
    r = np.random.default_rng(seed); n = int(dur * SR); x = 0.5 * norm(filt(r.standard_normal(n), 900, 9000)) + 0.5 * norm(filt(r.standard_normal(n), 250, 1800)); g = (r.random(n) > 0.9993).astype(float) * r.uniform(0.3, 1, n)
    return vel * norm(x + 5 * filt(g, 700, 6000))
def putter(dur, rate=17, vel=1.0, seed=3):   # a two-cylinder motor cab: separate explosions, a loose bonnet
    r = np.random.default_rng(seed); n = int(dur * SR); x = np.zeros(n); at = 0.0
    while at < dur - 0.09:
        m = int(0.08 * SR); t = tt(m); i = int(at * SR); x[i:i + m] += r.uniform(0.6, 1) * (np.sin(2 * np.pi * 88 * t) * np.exp(-t * 55) + 0.5 * filt(r.standard_normal(m), 200, 1600) * np.exp(-t * 70)); at += 1 / rate * r.uniform(0.93, 1.07)
    return vel * norm(x)
def rattle(dur, vel=1.0, rate=16, seed=4):   # iron tyres over granite setts
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = 0.4 * norm(filt(r.standard_normal(n), 60, 700)) * (0.7 + 0.3 * np.sin(2 * np.pi * 5.3 * t))
    for _ in range(int(rate * dur)):
        m = int(0.05 * SR); i = r.integers(0, max(1, n - m)); tm = tt(m); x[i:i + m] += r.uniform(0.1, 0.5) * (np.sin(2 * np.pi * r.uniform(220, 640) * tm) + filt(r.standard_normal(m), 400, 3000)) * np.exp(-tm * 90)
    return vel * norm(x)
def applause(dur, vel=1.0, people=16, rate=4.4, seed=3):
    r = np.random.default_rng(seed); n = int(dur * SR); x = np.zeros(n); m = int(0.03 * SR); tm = tt(m)
    for p in range(people):
        at = r.uniform(0, 0.25); f = r.uniform(900, 2200); g = r.uniform(0.4, 1); q = r.uniform(0.85, 1.15) * rate
        while at < dur - 0.04:
            i = int(at * SR); x[i:i + m] += g * r.uniform(0.7, 1) * filt(r.standard_normal(m), f * 0.6, f * 1.9, 2) * np.exp(-tm * 160); at += 1 / q * r.uniform(0.9, 1.1)
    return vel * norm(x)
def flashpowder(vel=1.0, seed=5):   # magnesium powder in an open tray: a soft whump and a hiss
    r = np.random.default_rng(seed); n = int(0.9 * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 120, 1400) * np.exp(-t * 13) + 0.45 * filt(r.standard_normal(n), 2500, 11000) * np.exp(-t * 6)) * np.minimum(1, t / 0.006)
def ratchet(vel=1.0, k=5, gap=0.035, f=2600, seed=6):   # steel teeth: handcuffs, a latch
    r = np.random.default_rng(seed); n = int((k * gap + 0.12) * SR); x = np.zeros(n)
    for j in range(k):
        m = int(0.05 * SR); tm = tt(m); i = int(j * gap * SR); x[i:i + m] += (0.6 + 0.1 * j) * (np.sin(2 * np.pi * f * r.uniform(0.95, 1.05) * tm) * np.exp(-tm * 110) + 0.6 * filt(r.standard_normal(m), 1500, 9000) * np.exp(-tm * 200))
    return vel * norm(x)
def phonebell(dur=0.55, vel=1.0):   # a desk telephone's two gongs
    n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for j in range(int(dur * 22)):
        i = int(j / 22 * SR); m = n - i; f = 1980 if j % 2 else 2230; x[i:] += (np.sin(2 * np.pi * f * t[:m]) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t[:m])) * np.exp(-t[:m] * 9)
    return vel * norm(x) * np.clip((dur - t) / 0.12, 0, 1)
def clock_tick(vel=1.0, hi=True):
    n = int(0.05 * SR); t = tt(n); f = 1900 if hi else 1350; return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 170) + 0.5 * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t * 240) + 0.25 * nz(n) * np.exp(-t * 500))
def peghook(vel=1.0, seed=7):   # an iron hook letting go of a frame
    r = np.random.default_rng(seed); n = int(0.3 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 1730 * t) * np.exp(-t * 34) + 0.6 * np.sin(2 * np.pi * 2890 * t) * np.exp(-t * 46) + 0.8 * np.sin(2 * np.pi * 240 * t) * np.exp(-t * 40) + 0.5 * filt(r.standard_normal(n), 400, 4000) * np.exp(-t * 70)) * np.minimum(1, t / 0.001)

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

fx = Bus()
def fade(x, a=0.15, r=0.3): return x * seg(len(x), a, r)
def shaped(x, pts): return x * env_pts(pts, len(x))
def trotters(t0, t1, rate, g0, g1, pan, seed):   # a pair at the trot: iron on granite, two beats close together, fading as they go
    j = 0
    while t0 + j / rate < t1:
        at = t0 + j / rate; k = (at - t0) / (t1 - t0); g = g0 + (g1 - g0) * k
        fx.add(hoof(1.0, seed + j), at, g, pan); fx.add(hoof(0.8, seed + 50 + j), at + 0.045 + 0.02 * hsh(j, seed), g * 0.7, pan); j += 1
# ---- 1. hook: cloth, hands on gilt wood, four iron hooks, soft soles backing away, the turn of a head ----
fx.add(swish(0.8, 0.5, 3), 0.05, 0.012, 0.0); fx.add(thud(0.6, 4, 190), 0.60, 0.022, -0.3); fx.add(thud(0.6, 5, 200), 0.63, 0.020, 0.3); fx.add(creak(0.42, 1.0, 230, 6), 0.88, 0.022, 0.1)
fx.add(peghook(1.0, 7), 1.10, 0.034, -0.35); fx.add(peghook(0.9, 8), 1.17, 0.030, 0.35); fx.add(peghook(0.8, 9), 1.30, 0.022, -0.3); fx.add(peghook(0.8, 10), 1.36, 0.022, 0.3)
for j, at in enumerate([1.52, 1.90, 2.26]): fx.add(footstep(1.0, True), at, 0.030, -0.15 + 0.3 * (j % 2)); fx.add(creak(0.2, 0.7, 330, 11 + j), at + 0.05, 0.006, 0.1)
fx.add(whoosh(0.62, 0.8), 2.36, 0.022, 0.35); fx.add(whoosh(0.66, 0.8), 3.22, 0.020, -0.2); fx.add(swish(0.8, 0.5, 14), 3.55, 0.012, 0.0); fx.add(thud(0.9, 15, 100), 4.22, 0.050, 0.0); fx.add(creak(0.3, 0.7, 210, 16), 4.28, 0.008, 0.1)
# ---- 2. gone: a room finds out ----
fx.add(shaped(crowd(1.6, 1.0, 20, 1.05), [(0, 0), (0.10, 1), (0.5, 0.75), (1.6, 0)]), 4.98, 0.020, 0.0)
for j, at in enumerate(walk_steps(4.7, 1.9, STR(0.95), 4.98, 6.35)): fx.add(boot(1.0, 21 + j), at, 0.030, 0.55 - 0.08 * j)
fx.add(jingle(0.8, 28), 5.3, 0.006, 0.4)
# ---- 3. steal: a stone stairwell: the frame against the wall, the panel sliding free, a breath of cloth ----
fx.add(shaped(filt(np.random.default_rng(30).standard_normal(int(0.95 * SR)), 300, 2600) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * tt(int(0.95 * SR)))), [(0, 0), (0.15, 1), (0.7, 0.8), (0.95, 0)]), 6.42, 0.0085, 0.25); fx.add(thud(0.9, 31, 150), 6.40, 0.030, 0.25); fx.add(thud(0.8, 32, 230), 7.36, 0.026, 0.3); fx.add(swish(0.7, 0.4, 33), 7.75, 0.009, 0.2)
# ---- 4. out: Paris on an August morning ----
for j, at in enumerate(walk_steps(8.2, 1.15, STR(0.8), 8.35, 10.3)): fx.add(boot(1.0, 40 + j), at, 0.034 * max(0.2, 1 - 0.38 * max(0, at - 9.1)), 0.05)
trotters(8.42, 10.95, 2.9, 0.016, 0.008, -0.45, 50); trotters(8.55, 10.95, 2.7, 0.006, 0.015, -0.2, 160); fx.add(shaped(rattle(2.7, 1.0, 17, 60), [(0, 0.5), (0.3, 1), (1.6, 0.7), (2.7, 0)]), 8.38, 0.016, -0.35); fx.add(shaped(putter(2.6, 17, 1.0, 61), [(0, 0), (0.3, 1), (2.6, 0.2)]), 8.45, 0.011, 0.1)
fx.add(shaped(murmur(2.6, 1.0, 62, 9), [(0, 0), (0.3, 1), (2.6, 0)]), 8.4, 0.007, 0.3); fx.add(sparrow(1.0, 63), 9.3, 0.007, 0.6); fx.add(sparrow(1.0, 64), 10.25, 0.007, -0.6); fx.add(bigben(392, 2.6, 1.0), 9.62, 0.012, -0.5); fx.add(whoosh(1.2, 0.7), 9.25, 0.009, 0.0)
# ---- 5. narrator, beside the empty place: a photographer at work ----
fx.add(fade(murmur(1.9, 1.0, 70, 8), 0.3, 0.3), 10.9, 0.007, 0.2); fx.add(shutter(0.8), 11.60, 0.014, 0.55); fx.add(flashpowder(1.0, 71), 11.62, 0.040, 0.5); fx.add(footstep(0.8, True), 12.3, 0.014, -0.5)
# ---- 6. thief: the locked door on the stairs; a plumber's key; daylight ----
fx.add(ratchet(0.9, 3, 0.05, 1900, 80), 13.02, 0.020, -0.2); fx.add(thud(0.7, 81, 170), 13.30, 0.030, -0.2); fx.add(creak(0.95, 1.0, 175, 82), 13.38, 0.024, -0.25); fx.add(shaped(murmur(1.3, 1.0, 83, 6), [(0, 0), (0.5, 1), (1.3, 0.2)]), 13.9, 0.005, -0.4); fx.add(sparrow(1.0, 84), 14.25, 0.009, -0.4); fx.add(sparrow(0.9, 85), 14.95, 0.006, -0.3); fx.add(thud(0.6, 86, 120), 14.38, 0.018, -0.3); fx.add(swish(0.6, 0.35, 87), 14.2, 0.007, 0.0)
# ---- 7. mug: the file card ----
fx.add(paper(1.0, 0.45), 15.46, 0.024, 0.0); fx.add(rustle(0.4, 0.6, 60), 15.62, 0.006, 0.1); fx.add(seal_press(1.0), 16.42, 0.050, 0.0); fx.add(thud(0.8, 90, 95), 16.42, 0.035)
# ---- 8. work: the shop: a light hammer, glass going into its frame ----
for j, at in enumerate([17.52, 17.80, 18.10]): fx.add(hammer_nail(0.7, 91 + j), at, 0.012, 0.65)
fx.add(shaped(ping(2650, 0.8, 1.0, 0.1), [(0, 0.5), (0.8, 0)]), 18.70, 0.0045, 0.0); fx.add(thud(0.7, 95, 260), 18.72, 0.024, 0.0); fx.add(clink(0.7, 96), 18.74, 0.008, 0.05); fx.add(swish(0.5, 0.5, 97), 17.95, 0.005, 0.0)
# ---- 9. plan: a sheet, a pen line, two pins ----
fx.add(paper(0.9, 0.4), 19.08, 0.018, 0.0); fx.add(fade(pen(0.75, 1.0, 100), 0.05, 0.08), 19.58, 0.009, 0.0)
# ---- 10. hidden: a nib, a clock, a stove, a chair ----
fx.add(fade(pen(1.75, 1.0, 110), 0.05, 0.1), 20.72, 0.011, 0.15); fx.add(creak(0.3, 0.8, 240, 111), 21.5, 0.008, 0.2)
for j in range(5): fx.add(clock_tick(1.0, j % 2 == 0), 20.75 + 0.45 * j, 0.010, 0.55)
fx.add(shaped(whoosh(1.0, 0.8), [(0, 1), (1, 1)]), 21.6, 0.008, 0.0)
# ---- 11. years: seasons at the window, the trunk ----
fx.add(shaped(wind(2.3, 1.0, 120, 640), [(0, 0), (0.4, 1), (0.9, 0.25), (1.4, 0.9), (2.3, 0)]), 22.65, 0.012, -0.2); fx.add(ratchet(0.9, 2, 0.06, 1500, 121), 23.18, 0.018, -0.1); fx.add(creak(0.85, 1.0, 150, 122), 23.28, 0.020, -0.1); fx.add(thud(0.8, 123, 120), 24.14, 0.030, -0.25); fx.add(rustle(0.4, 0.5, 60), 23.9, 0.005, 0.0)
# ---- 12. map: the night express ----
fx.add(steam_whistle(0.75, 1.0), 25.02, 0.014, -0.25)
for j in range(15): at = 24.94 + 0.147 * j; fx.add(chuff(1.0, 130 + j), at, (0.026 if j % 4 == 0 else 0.015) * (1 if at < 26.8 else 0.6), -0.3 + 0.04 * j)
fx.add(shaped(rattle(2.3, 1.0, 22, 131), [(0, 0), (0.4, 1), (1.8, 0.9), (2.3, 0)]), 24.9, 0.010, 0.0)
# ---- 13. hotel: latches, the false bottom, a Florentine bell ----
fx.add(ratchet(0.8, 2, 0.05, 1700, 140), 27.22, 0.014, -0.25); fx.add(creak(0.36, 1.0, 200, 141), 27.24, 0.020, -0.25); fx.add(thud(0.8, 142, 190), 27.57, 0.026, -0.3); fx.add(swish(0.7, 0.6, 143), 27.8, 0.009, -0.1); fx.add(bigben(330, 3.0, 1.0), 28.42, 0.012, 0.55); fx.add(bigben(247, 2.6, 1.0), 29.0, 0.008, 0.6); fx.add(footstep(0.8, True), 28.62, 0.014, 0.4)
# ---- 14. recognised: glass over varnish, one sharp breath ----
fx.add(swish(0.5, 0.7, 150), 29.45, 0.005, 0.1); fx.add(clink(0.5, 151), 29.72, 0.004, 0.1); m_ = int(0.34 * SR); fx.add(filt(np.random.default_rng(152).standard_normal(m_), 900, 3600) * np.sin(np.pi * tt(m_) / 0.34) ** 1.5 * 0.4, 30.55, 0.020, 0.0)
# ---- 15. the call: the crank, the bell, boots passing the window ----
for j in range(4): fx.add(ratchet(0.6, 3, 0.03, 1200, 160 + j), 31.58 + 0.11 * j, 0.011, -0.35)
fx.add(phonebell(0.42, 1.0), 31.66, 0.014, -0.35); fx.add(ratchet(0.8, 1, 0.03, 1500, 165), 32.12, 0.013, -0.3); fx.add(shaped(murmur(1.2, 1.0, 166, 3), [(0, 0), (0.1, 1), (1.2, 0)]), 32.15, 0.004, -0.35)
for j, at in enumerate(walk_steps(31.6, 1.05, STR(0.8), 31.75, 33.7)): fx.add(boot(1.0, 170 + j), at, 0.017, 0.5 - 0.06 * j); fx.add(boot(1.0, 180 + j), at + 0.21, 0.012, 0.6 - 0.06 * j)
# ---- 16. arrest: rain, three pairs of boots, steel ----
for w, (o, g, p) in enumerate([(0.0, 1.0, 0.0), (0.03, 0.8, -0.4), (0.05, 0.8, 0.4)]):
    for j, at in enumerate(walk_steps(33.4, 0.95, STR(0.62), 33.6, 35.5)): fx.add(boot(1.0, 190 + j + 9 * w), at + o, 0.026 * g, p); fx.add(splash(0.6, 220 + j + 9 * w), at + o + 0.01, 0.006 * g, p)
fx.add(ratchet(1.0, 6, 0.032, 2500, 195), 34.18, 0.030, 0.05); fx.add(jingle(0.8, 196), 34.42, 0.010, 0.05); fx.add(shaped(murmur(1.9, 1.0, 197, 9), [(0, 0), (0.3, 1), (1.4, 0.9), (1.9, 0)]), 33.55, 0.009, -0.4)
# ---- 17. recovered: applause under stone, two trays of flash powder ----
fx.add(shaped(applause(2.5, 1.0, 20, 4.4, 200), [(0, 0), (0.4, 0.8), (1.3, 1), (1.9, 0.9), (2.5, 0)]), 35.2, 0.022, 0.1); fx.add(shaped(crowd(2.2, 1.0, 201, 1.1), [(0, 0), (1.2, 0.6), (1.45, 1), (2.2, 0)]), 35.3, 0.010, -0.2)
for j, at in enumerate(walk_steps(35.0, 0.95, STR(0.5), 35.4, 36.62)): fx.add(footstep(1.0, False), at, 0.014, -0.15 + 0.3 * (j % 2))
fx.add(shutter(1.0), 36.59, 0.022, -0.35); fx.add(flashpowder(1.0, 202), 36.62, 0.050, -0.35); fx.add(flashpowder(0.9, 203), 36.67, 0.040, 0.4)
# ---- 18. narrator at the kiosk: a street with news in it ----
trotters(37.8, 40.0, 2.8, 0.007, 0.010, -0.5, 300); fx.add(shaped(rattle(2.5, 1.0, 14, 210), [(0, 0), (0.4, 1), (2.0, 0.8), (2.5, 0)]), 37.65, 0.009, -0.4); fx.add(rustle(0.5, 0.8, 90), 37.95, 0.009, 0.1); fx.add(paper(0.6, 0.3), 39.1, 0.009, 0.1); fx.add(sparrow(1.0, 211), 38.75, 0.006, 0.6); fx.add(shaped(murmur(2.4, 1.0, 212, 7), [(0, 0), (0.3, 1), (2.0, 1), (2.4, 0)]), 37.7, 0.006, 0.4)
# ---- 19-20. the queue, then her return ----
fx.add(shaped(murmur(3.0, 1.0, 220, 14), [(0, 0), (0.4, 1), (2.4, 1), (3.0, 0)]), 40.0, 0.011, -0.1)
for j in range(7): fx.add(footstep(1.0, True), 40.3 + 0.36 * j + 0.12 * hsh(j, 1), 0.011, -0.6 + 1.2 * hsh(j, 2))
fx.add(shaped(crowd(1.8, 1.0, 230, 1.15), [(0, 0), (0.35, 1), (1.1, 0.7), (1.8, 0)]), 42.8, 0.015, 0.0); fx.add(shutter(0.9), 43.53, 0.016, -0.55); fx.add(flashpowder(0.9, 231), 43.55, 0.036, -0.5)
# ---- 21. today: a soft hall full of telephones ----
fx.add(shaped(murmur(4.0, 1.0, 240, 16), [(0, 0), (0.5, 1), (1.6, 0.9), (2.8, 0.35), (4.0, 0)]), 44.2, 0.011, 0.0)
for i in range(9):
    at = 44.5 + i * 0.41 + 0.2 * hsh(i, 9)
    if at < 47.4: fx.add(shutter(0.8), at, 0.011 if at < 46 else 0.006, (hsh(i, 11) - 0.5) * 1.6)
# ---- overlay events ----
EV = json.load(open('events.json'))
for e in EV:
    k, at = e['kind'], e['t']
    if k == 'tick':
        if e.get('soft'): fx.add(clock_tick(0.9, True), at, 0.012)
        else: fx.add(click(1.0, 0.02, 1100, 6000), at, 0.014); fx.add(bell(1568, 0.9, 1.0), at, 0.006)
    elif k == 'print': fx.add(paper(0.9, 0.25), at - 0.12, 0.018, 0.1); fx.add(thud(0.6, int(at * 10), 150), at, 0.018, 0.1)
    elif k == 'pin': fx.add(click(1.0, 0.03, 700, 4200), at, 0.022, -0.2 + 0.1 * (int(at * 10) % 5)); fx.add(thud(0.7, int(at * 100), 210), at, 0.020)
    elif k in ('hdr', 'title', 'end'): fx.add(whoosh(0.5, 0.5), at - 0.1, 0.0035)
    elif k == 'chip': fx.add(click(0.7, 0.02, 1200, 5000), at + 0.05, 0.0040, -0.2)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.122), (4.2, 1.122), (4.6, 1.000), (6.2, 1.000), (6.6, 1.778), (8.1, 1.778), (8.5, 1.122), (10.8, 1.122), (11.3, 1.000), (12.6, 1.122), (13.3, 1.778), (15.2, 1.778), (15.6, 1.000), (16.9, 1.000), (17.4, 1.778), (18.9, 1.778), (19.3, 1.413), (20.4, 1.413), (20.8, 1.413), (24.4, 1.413), (24.8, 1.000), (26.9, 1.000), (27.3, 1.259), (29.3, 1.259), (29.6, 1.778), (31.3, 1.778), (31.6, 1.122), (33.5, 1.122), (33.8, 1.000), (35.0, 1.000), (35.5, 1.778), (36.35, 1.585), (36.6, 1.000), (37.4, 1.122), (37.9, 1.778), (40.0, 1.778), (40.4, 1.585), (42.8, 1.585), (43.4, 1.122), (44.0, 1.259), (44.6, 1.585), (47.5, 1.413), (49, 1.413)]   # evens the effects out from scene to scene
fx.y *= env_pts(FXENV)

# ================= MUSIC =================
music = np.zeros((2, N))
def put(x, at, gain=1.0, pan=0.0, bus=None):
    bus = music if bus is None else bus
    i = int(round(at * SR)); st = pan_st(x, pan) if x.ndim == 1 else x
    if i < 0: st = st[:, -i:]; i = 0
    L = min(st.shape[1], N - i)
    if L > 0: bus[:, i:i + L] += gain * st[:, :L]
def line(seq, fn, gain=1.0, pan=0.0):   # [(note, start, length), ...]
    for nm, at, d in seq: put(fn(hz(nm), d), at, gain, pan)
def rel(n, dur, a, r): t = tt(n); return np.minimum(1, t / a) * np.clip((dur + r - t) / r, 0, 1)
def tremolo(notes, dur, vel=0.2, rate=11, bright=1700, att=0.3, rl=0.3): x = strings(notes, dur, vel, att, rl, bright); return x * (0.62 + 0.38 * np.sin(2 * np.pi * rate * tt(len(x))))
def clarinet(f, dur, vel=0.2):   # odd harmonics, a soft reed, vibrato only on held notes
    n = int((dur + 0.07) * SR); t = tt(n); ph = 2 * np.pi * np.cumsum(f * (1 - 0.008 * np.exp(-t / 0.025)) * (1 + 0.0026 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - 0.25) / 0.25, 0, 1))) / SR
    x = np.sin(ph) + 0.06 * np.sin(2 * ph) + 0.42 * np.sin(3 * ph) + 0.05 * np.sin(4 * ph) + 0.2 * np.sin(5 * ph) + 0.09 * np.sin(7 * ph) + 0.04 * np.sin(9 * ph) + 0.02 * filt(nz(n), 1500, 6000)
    return vel * norm(filt(x, 80, 4200, 2)) * rel(n, dur, 0.03, 0.07)
def bassoon(f, dur, vel=0.25):
    n = int((dur + 0.06) * SR); t = tt(n); ph = 2 * np.pi * f * np.cumsum(1 + 0.004 * np.sin(2 * np.pi * 5 * t)) / SR
    x = 0.7 * np.sin(ph) + np.sin(2 * ph) + 0.9 * np.sin(3 * ph) + 0.55 * np.sin(4 * ph) + 0.35 * np.sin(5 * ph) + 0.2 * np.sin(6 * ph) + 0.12 * np.sin(8 * ph)
    return vel * norm(filt(x, 60, 1900, 2)) * rel(n, dur, 0.018, 0.06)
def accordion(notes, dur, vel=0.2, att=0.04, rl=0.09):   # a musette: three reeds a few cents apart, a breath of bellows
    notes = notes if isinstance(notes, list) else [notes]; n = int((dur + rl) * SR); t = tt(n); x = np.zeros(n)
    for nm in notes:
        f = hz(nm) if isinstance(nm, str) else nm
        for c in (-9, 0, 11): ph = np.cumsum(f * 2 ** (c / 1200) * np.ones(n)) / SR + rng.uniform(0, 1); s = np.sign(np.sin(2 * np.pi * ph)) * 0.5 + (2 * (ph % 1) - 1) * 0.6; x += s
    return vel * norm(filt(x, 160, 3400, 2)) * rel(n, dur, att, rl) * (0.93 + 0.07 * np.sin(2 * np.pi * 1.3 * t))
def cello(f, dur, vel=0.25):
    n = int((dur + 0.12) * SR); t = tt(n); ph = np.cumsum(f * (1 + 0.0048 * np.sin(2 * np.pi * 5.4 * t) * np.clip((t - 0.18) / 0.25, 0, 1))) / SR; s = (2 * (ph % 1) - 1) + 0.5 * (2 * ((ph * 1.0012 + 0.4) % 1) - 1) + 0.05 * filt(nz(n), 1200, 5000)
    x = 0.6 * filt(s, 60, 800, 2) + 0.4 * filt(s, 220, 420, 2) + 0.25 * filt(s, 900, 2400, 2); return vel * norm(x) * rel(n, dur, 0.06, 0.12)
def violins(f, dur, vel=0.25): return strings([f, f * 1.0009], dur + 0.12, vel, 0.07, 0.16, 3600, 0.005)
def mandolin(f, dur, vel=0.2, rate=13.5):   # paired strings struck back and forth
    x = np.zeros(int((dur + 0.5) * SR))
    for j, at in enumerate(np.arange(0, dur - 0.02, 1 / rate)):
        s = pluck(f, 0.42, 0.75, 0.989) + 0.8 * pluck(f * 1.0035, 0.42, 0.75, 0.989); s = s * (1.0 if j % 2 == 0 else 0.72) * (0.8 + 0.2 * min(1, at / 0.2)); i = int((at + rng.uniform(-0.002, 0.002)) * SR); i = max(0, i); x[i:i + len(s)] += s[:max(0, len(x) - i)]
    return vel * norm(filt(x, 180, 7500, 2)) * seg(len(x), 0.002, 0.3)
def bdrum(vel=1.0):
    n = int(0.6 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(52 * (1 + 1.2 * np.exp(-t * 30))) / SR) * np.exp(-t * 7) + 0.2 * filt(nz(n), 50, 400) * np.exp(-t * 30))
def snare(vel=1.0, dur=0.13):
    n = int(dur * SR); t = tt(n); return vel * norm(filt(nz(n), 900, 7000) * np.exp(-t * 34) + 0.4 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 40)) * np.minimum(1, t / 0.001)
def triangle(vel=1.0, dur=1.4):
    n = int(dur * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * t) for f, a in [(3310, 1), (5230, 0.7), (7420, 0.5)])) * np.exp(-t * 4.5) * np.minimum(1, t / 0.0008)
def waltz(t0, q, chords, t1=99, vel=1.0, acc=True, drum=False):   # oom-pah-pah: a plucked bass note, then two light chords; bass alternates root and fifth
    for b, ch in enumerate(chords):
        T0 = t0 + 3 * q * b
        if T0 >= t1 - 0.03: break
        put(pizz(hz(ch[0]), 0.40 * vel, 0.8), T0, 1.0, -0.08)
        if drum: put(bdrum(0.16 * vel), T0)
        for k in (1, 2):
            at = T0 + k * q
            if at >= t1 - 0.03: break
            for j, nm in enumerate(ch[1:]): put(pizz(hz(nm), (0.15 if k == 1 else 0.12) * vel, 0.4), at + 0.004 * j, 1.0, 0.25 - 0.12 * j)
            if acc: put(accordion(ch[1:], q * 0.42, 0.085 * vel, 0.02, 0.07), at, 1.0, 0.35)
            if drum: put(brushes(0.05 * vel), at, 1.0, 0.2)
def tune(seq, t0, q, fn, gain=1.0, pan=0.0, t1=99, leg=0.94):   # [(note, beats), ...]
    at = t0
    for nm, k in seq:
        if at >= t1 - 0.04: break
        if nm: put(fn(hz(nm), min(k * q, t1 - at) * leg), at, gain, pan)
        at += k * q
# the "smile" theme: it leans up a half step, looks away, and never quite lands in the minor
SM = [('G4', 1.5), ('Ab4', 0.5), ('G4', 1), ('Eb5', 2), ('D5', 1), ('C5', 1), ('B4', 1), ('D5', 1), ('G4', 3)]
SM2 = [('G4', 1.5), ('Ab4', 0.5), ('G4', 1), ('F5', 2), ('Eb5', 1), ('D5', 1), ('C5', 1), ('B4', 1), ('C5', 3)]
SJ = [('G4', 1.5), ('A4', 0.5), ('G4', 1), ('E5', 2), ('D5', 1), ('C5', 1), ('B4', 1), ('D5', 1), ('G5', 3)]          # and in the major, where it does
SJ2 = [('A5', 1.5), ('G5', 0.5), ('E5', 1), ('F5', 2), ('E5', 1), ('D5', 1), ('E5', 1), ('B4', 1), ('C5', 3)]
UP = lambda s, k: [(n and n[:-1] + str(int(n[-1]) + k), d) for n, d in s]

# ---- hook (0-4.9): dawn, an empty gallery. A clock, one low string, three notes of the smile; the air tightens as she comes off the wall ----
put(strings(['C2', 'G2'], 4.35, 0.24, 0.02, 0.10, 700), 0.0); put(pizz(hz('C2'), 0.42, 0.9), 0.02); put(celesta(hz('G5'), 1.8, 0.16), 0.02, 1.0, 0.2); put(celesta(hz('Ab5'), 1.2, 0.13), 0.44, 1.0, 0.2); put(celesta(hz('G5'), 1.6, 0.14), 0.62, 1.0, 0.2)
for j in range(10): at = 0.42 * j; put(pizz(hz('C3' if j % 2 == 0 else 'G2'), 0.15 + 0.012 * j, 0.35), at + 0.42, 1.0, -0.2); put(woodblock(0.045, 1150 if j % 2 else 920), at + 0.42, 1.0, 0.35)
put(tremolo(['Eb4', 'G4'], 2.9, 0.12, 11, 2000, 1.2, 0.08), 1.35, 1.0, 0.25); put(tremolo(['F#4', 'C5'], 1.6, 0.10, 12, 2400, 1.0, 0.05), 2.65, 1.0, -0.25); line([('C3', 1.36, 0.75), ('Eb3', 2.12, 0.6), ('F#3', 2.75, 1.42)], lambda f, d: cello(f, d, 0.22), 1.0, -0.15)
put(riser(1.2, 0.11, 400, 5000), 3.02); put(boom(1.9, 0.42, 60, 30), 4.24)                                  # "suddenly": everything stops on the empty wall
put(celesta(hz('F#5'), 1.6, 0.15), 4.62, 1.0, 0.15)
# ---- gone (4.95-6.3): the alarm: a shiver in the strings, a bassoon that does not know where to look ----
put(brass(['C3', 'F#3', 'A3'], 0.55, 0.20, 0.02, 0.35, 2200), 4.97, 1.0, 0.05); put(tremolo(['C4', 'Eb4', 'F#4', 'A4'], 1.35, 0.17, 12, 2600, 0.03, 0.30), 4.97, 1.0, 0.1); put(timp(hz('C2'), 0.30, 1.4), 4.97)
line([('C3', 5.40, 0.16), ('Eb3', 5.60, 0.16), ('D3', 5.80, 0.16), ('F#2', 6.0, 0.24)], lambda f, d: bassoon(f, d, 0.18), 1.0, 0.2)
# ---- steal / out (6.3-10.95): the sly waltz; accordion and full street band when he walks out into Paris ----
Q = 0.42
Cm = ['C3', 'Eb4', 'G4', 'C5']; G7 = ['G2', 'D4', 'F4', 'B4']; Fm = ['F2', 'C4', 'F4', 'Ab4']; Abm = ['Ab2', 'C4', 'Eb4', 'Ab4']
waltz(6.3, Q, [Cm, G7], 8.8, 0.95, False); tune(SM[:6], 6.3, Q, lambda f, d: clarinet(f, d, 0.23), 1.0, 0.1, 8.82)
put(strings(['C3', 'G3'], 1.3, 0.10, 0.2, 0.3, 1100), 6.3); put(strings(['B2', 'F3'], 1.25, 0.10, 0.2, 0.3, 1100), 7.56)
waltz(8.82, Q, [Fm, G7], 10.95, 1.0, True, True); tune([('Ab4', 1.5), ('Bb4', 0.5), ('C5', 1), ('F5', 1), ('D5', 1)], 8.82, Q, lambda f, d: accordion(f, d, 0.17), 1.0, 0.12, 10.93); tune([('Ab4', 1.5), ('Bb4', 0.5), ('C5', 1), ('F5', 1), ('D5', 1)], 8.82, Q, lambda f, d: violins(f, d, 0.11), 1.0, -0.2, 10.93)
# ---- narrator (10.95-12.7): the band stops to listen ----
put(pizz(hz('G2'), 0.36, 0.9), 10.97); put(strings(['G3', 'B3', 'F4'], 1.8, 0.10, 0.25, 0.4, 1500), 10.95); line([('B4', 11.36, 0.2), ('C5', 11.58, 0.2), ('D5', 11.80, 0.5)], lambda f, d: clarinet(f, d, 0.13), 1.0, 0.25); put(celesta(hz('Ab5'), 1.3, 0.12), 12.1, 1.0, 0.25); put(celesta(hz('G5'), 1.3, 0.11), 12.38, 1.0, 0.25)
# ---- thief (12.7-15.5): the theme goes underground: low cello, footfall pizzicato; light and a horn as the door opens ----
for j in range(7): put(pizz(hz(['C2', 'G2', 'C2', 'G2', 'Ab1', 'Eb2', 'G1'][j]), 0.30, 0.7), 12.74 + 0.4 * j, 1.0, -0.1); put(pizz(hz(['Eb3', 'Eb3', 'F#3', 'F#3', 'Eb3', 'Ab3', 'B2'][j]), 0.13, 0.35), 12.94 + 0.4 * j, 1.0, 0.25)
line([('G2', 12.74, 0.58), ('Ab2', 13.34, 0.18), ('G2', 13.54, 0.38), ('Eb3', 13.94, 0.78), ('D3', 14.74, 0.38), ('B2', 15.14, 0.34)], lambda f, d: cello(f, d, 0.27), 1.0, -0.1); put(tremolo(['G4', 'C5'], 1.2, 0.08, 10, 2200, 0.9, 0.25), 13.4, 1.0, 0.25); put(horn(hz('Eb4'), 0.9, 0.10), 14.1, 1.0, 0.2); put(strings(['Ab3', 'C4', 'Eb4'], 1.4, 0.11, 0.35, 0.3, 1900), 14.1)
# ---- mug (15.5-17.4): his name, on two chords ----
put(brass(['C2', 'G2', 'C3', 'Eb3'], 0.72, 0.27, 0.03, 0.35, 1900), 15.80); put(timp(hz('C2'), 0.36, 1.5), 15.80); put(strings(['C3', 'G3', 'Eb4'], 0.7, 0.14, 0.03, 0.25, 2200), 15.80); put(brass(['Ab1', 'Eb2', 'Ab2', 'C3', 'F#3'], 0.95, 0.27, 0.03, 0.45, 2100), 16.42); put(timp(hz('Ab1'), 0.36, 1.6), 16.42); put(strings(['C4', 'F#4'], 1.0, 0.13, 0.03, 0.4, 2400), 16.42, 1.0, 0.15); put(celesta(hz('G5'), 1.2, 0.11), 17.05, 1.0, 0.2)
# ---- work (17.4-19.15): a sunny workshop, years before: the waltz in E flat, harp and clarinet ----
P = 0.40
for b, ch in enumerate([['Eb3', 'Bb3', 'G4'], ['Bb2', 'F3', 'D4', 'Ab4']]):
    for k, nm in enumerate((ch * 3)[:6]): at = 17.44 + b * 3 * P * 0.75 + k * P * 0.375; put(harp(hz(nm), 1.3, 0.16), at, 1.0, -0.25 + 0.08 * k)
put(strings(['Eb3', 'G3', 'Bb3'], 0.95, 0.10, 0.15, 0.2, 1700), 17.42); put(strings(['D3', 'F3', 'Bb3'], 0.95, 0.10, 0.15, 0.2, 1700), 18.32); line([('Bb4', 17.46, 0.4), ('C5', 17.9, 0.14), ('Bb4', 18.06, 0.26), ('G5', 18.36, 0.5), ('F5', 18.88, 0.26)], lambda f, d: clarinet(f, d, 0.19), 1.0, 0.15)
# ---- plan (19.15-20.7): he works it out: a ticking figure that climbs a step at a time ----
for j in range(12): at = 19.18 + 0.126 * j; put(pizz(hz(['C3', 'G3', 'Eb4', 'G3', 'D3', 'Ab3', 'F4', 'Ab3', 'Eb3', 'B3', 'G4', 'B3'][j]), 0.20 + 0.01 * j, 0.3), at, 1.0, -0.2 + 0.4 * (j % 2)); put(woodblock(0.04 if j % 2 else 0.065, 1050), at, 1.0, 0.3)
put(strings(['C2'], 1.5, 0.18, 0.05, 0.12, 800), 19.18); put(tremolo(['C4', 'G4'], 1.5, 0.07, 12, 2200, 1.2, 0.08), 19.18, 1.0, 0.2)
# ---- hidden (20.7-22.7): the detective writes; a pompous bassoon; under the table, she smiles ----
for j, (b, c) in enumerate([('C2', 'Eb3'), ('G2', 'D3'), ('C2', 'Eb3')]): put(pizz(hz(b), 0.34, 0.7), 20.74 + 0.44 * j); put(pizz(hz(c), 0.14, 0.3), 20.96 + 0.44 * j, 1.0, 0.2)
line([('G3', 20.74, 0.28), ('Ab3', 21.07, 0.08), ('G3', 21.18, 0.16), ('Eb4', 21.40, 0.36), ('D4', 21.84, 0.14)], lambda f, d: bassoon(f, d, 0.20), 1.0, -0.15); put(strings(['Ab2', 'C3', 'F#3'], 0.95, 0.14, 0.3, 0.3, 1300), 21.95); put(tremolo(['C4', 'F#4'], 0.95, 0.08, 10, 2200, 0.35, 0.25), 21.95, 1.0, 0.25)
for nm, at in [('G5', 22.16), ('Ab5', 22.40), ('G5', 22.54)]: put(celesta(hz(nm), 1.4, 0.15), at, 1.0, 0.15)
# ---- years (22.7-24.85): two years in twelve quickening bars of clockwork ----
at = 22.74; j = 0; g = 0.150
AR = ['C5', 'Eb5', 'G5', 'C6', 'Ab4', 'C5', 'Eb5', 'Ab5', 'F4', 'Ab4', 'D5', 'F5', 'G4', 'B4', 'D5', 'G5', 'C5', 'Eb5', 'G5', 'C6']
while at < 24.42 and j < 40: put(celesta(hz(AR[j % 20]), 0.8, 0.095), at, 1.0, -0.3 + 0.6 * (j % 4) / 3); put(harp(hz(AR[j % 20]) / 2, 0.7, 0.10), at, 1.0, 0.3 - 0.6 * (j % 4) / 3); put(woodblock(0.05 if j % 2 else 0.075, 1000 if j % 2 else 1250), at, 1.0, 0.1); at += g; g = max(0.066, g * 0.945); j += 1
for nm, a0, d in [('C3', 22.74, 0.62), ('Ab2', 23.34, 0.5), ('F2', 23.82, 0.36), ('G2', 24.16, 0.36)]: put(strings([nm, hz(nm) * 2], d + 0.15, 0.17, 0.05, 0.15, 1100), a0)
put(strings(['C3', 'G3', 'Eb4', 'C5'], 0.62, 0.20, 0.03, 0.35, 2300), 24.50); put(timp(hz('C2'), 0.24, 1.2), 24.50); put(triangle(0.05), 24.50, 1.0, 0.2)
# ---- map (24.85-27.2): the train: strings and brushes for wheels, the theme on clarinet, and Italy on the horizon ----
E = 0.147
for j in range(16):
    at = 24.90 + E * j; ch = [['C3', 'G3'], ['Ab2', 'Eb3'], ['F2', 'C3'], ['G2', 'D3']][j // 4]; put(strings([ch[0], ch[1]], E * 1.15, 0.22 if j % 4 == 0 else 0.13, 0.012, 0.05, 1500), at, 1.0, -0.1); put(snare(0.075 if j % 4 == 2 else 0.032), at, 1.0, 0.2); 
    if j % 4 == 0: put(bdrum(0.20), at)
line([('G4', 24.92, 0.40), ('Ab4', 25.36, 0.12), ('G4', 25.50, 0.27), ('Eb5', 25.79, 0.55), ('D5', 26.37, 0.27), ('C5', 26.67, 0.27), ('D5', 26.96, 0.22)], lambda f, d: clarinet(f, d, 0.19), 1.0, 0.12); line([('G3', 24.92, 0.55), ('Ab3', 25.50, 0.55), ('C4', 26.08, 0.55), ('B3', 26.67, 0.5)], lambda f, d: cello(f, d, 0.15), 1.0, -0.2)
# ---- hotel (27.2-29.35): Florence: a mandolin sings the theme; the bass is still uneasy ----
MA = [('G4', 27.24, 0.52), ('Ab4', 27.78, 0.16), ('G4', 27.96, 0.32), ('C5', 28.32, 0.34), ('Eb5', 28.68, 0.42), ('D5', 29.12, 0.22)]
line(MA, lambda f, d: mandolin(f, d, 0.21), 1.0, 0.15); line([(n[:-1] + str(int(n[-1]) - 1), a, d) for n, a, d in MA], lambda f, d: mandolin(f, d, 0.09, 12.2), 1.0, -0.25)
for j, (b, c) in enumerate([('C3', ['Eb4', 'G4']), ('G2', ['D4', 'F4']), ('Ab2', ['C4', 'Eb4']), ('F2', ['C4', 'Ab4'])]):
    at = 27.24 + 0.54 * j; put(pizz(hz(b), 0.30, 0.8), at, 1.0, -0.1); [put(harp(hz(k), 0.8, 0.10), at + 0.27 + 0.008 * i, 1.0, -0.3) for i, k in enumerate(c)]
put(strings(['C3', 'G3'], 1.1, 0.09, 0.2, 0.2, 1200), 27.24); put(strings(['Ab2', 'Eb3'], 1.1, 0.09, 0.2, 0.2, 1200), 28.30)
# ---- recognised (29.35-31.6): breath held over the glass, then he knows ----
put(strings(['G2', 'D3'], 1.2, 0.13, 0.25, 0.1, 900), 29.35); put(strings(['B5'], 1.15, 0.07, 0.4, 0.05, 5000, 0.002), 29.38, 1.0, 0.25)
for nm, at in [('G5', 29.46), ('Ab5', 29.86), ('G5', 30.04)]: put(celesta(hz(nm), 1.3, 0.14), at, 1.0, 0.15)
put(brass(['C3', 'F#3', 'C4'], 0.42, 0.20, 0.015, 0.25, 2600), 30.52); put(timp(hz('F#2'), 0.32, 1.2), 30.52); put(tremolo(['F#4', 'C5', 'Eb5'], 1.1, 0.13, 13, 3000, 0.02, 0.12), 30.52, 1.0, 0.1); line([('C3', 30.86, 0.14), ('D3', 31.04, 0.14), ('Eb3', 31.22, 0.14), ('F#3', 31.40, 0.18)], lambda f, d: bassoon(f, d, 0.15), 1.0, -0.2)
# ---- the call (31.6-33.6): the trap closes: an ostinato that will not stop climbing ----
E = 0.1225
for j in range(16):
    at = 31.62 + E * j; r_ = ['C3', 'C3', 'D3', 'Eb3'][j // 4]; put(strings([hz(r_) / 2, hz(r_)], E * 1.1, (0.22 if j % 4 == 0 else 0.14) + 0.004 * j, 0.01, 0.04, 1500 + 60 * j), at, 1.0, -0.1); put(pizz(hz(['G4', 'Ab4', 'G4', 'F#4'][j % 4]) * [1, 1, 1.1225, 1.1892][j // 4], 0.11 + 0.005 * j, 0.25), at, 1.0, 0.3); put(snare(0.02 + 0.004 * j), at, 1.0, 0.2)
    if j % 4 == 0: put(timp(hz(r_) / 2, 0.20 + 0.02 * (j // 4), 0.7), at)
put(tremolo(['G4', 'C5'], 1.0, 0.09, 13, 2600, 0.7, 0.05), 31.62, 1.0, 0.2); put(tremolo(['Ab4', 'D5'], 0.5, 0.12, 13, 3000, 0.1, 0.05), 32.60, 1.0, 0.2); put(tremolo(['B4', 'F5'], 0.55, 0.14, 14, 3400, 0.1, 0.04), 33.09, 1.0, 0.2); put(riser(0.9, 0.09, 500, 6000), 32.72)
# ---- the arrest (33.6-35.3): one great chord, his theme walked off in the low brass ----
put(brass(['C2', 'G2', 'C3', 'Eb3'], 0.68, 0.29, 0.02, 0.3, 2100), 33.62); put(timp(hz('C2'), 0.42, 1.5), 33.62); put(brass(['Ab1', 'Ab2', 'C3', 'Eb3', 'G3'], 1.05, 0.33, 0.02, 0.5, 2400), 34.32); put(timp(hz('Ab1'), 0.50, 1.8), 34.32); put(boom(2.0, 0.26, 56, 30), 34.32); put(cymbal(0.075, 1.8), 34.32); put(strings(['Ab3', 'C4', 'Eb4', 'G4'], 1.05, 0.18, 0.02, 0.5, 2700), 34.32)
line([('G3', 33.64, 0.42), ('Ab3', 34.08, 0.2), ('G3', 34.34, 0.4), ('D3', 34.78, 0.4)], lambda f, d: cello(f, d, 0.24), 1.0, -0.15)
# ---- recovered (35.3-37.65): the clouds part: the same notes, one of them raised a half step ----
put(strings(['G2', 'D3', 'G3', 'B3', 'D4'], 1.42, 0.17, 0.35, 0.25, 1900), 35.22); line([('G4', 35.36, 0.52), ('A4', 35.90, 0.16), ('G4', 36.08, 0.46)], lambda f, d: horn(f, d + 0.12, 0.17), 1.0, -0.1); put(swell_cym(0.9, 0.05), 35.74, 1.0, 0.1)
for j, nm in enumerate(['C4', 'E4', 'G4', 'C5', 'E5', 'G5', 'C6']): put(harp(hz(nm), 1.8, 0.14), 36.36 + 0.042 * j, 1.0, -0.4 + 0.13 * j)
put(strings(['C3', 'G3', 'E4', 'C5'], 1.25, 0.24, 0.05, 0.5, 2700), 36.62); put(violins(hz('E5'), 0.72, 0.17), 36.62, 1.0, 0.2); put(violins(hz('D5'), 0.3, 0.14), 37.36, 1.0, 0.2); put(timp(hz('C2'), 0.26, 1.6), 36.62); put(triangle(0.05), 36.62, 1.0, 0.3)
# ---- narrator (37.65-40.1): the waltz again, in the major and in good humour ----
Q2 = 0.408
CM = ['C3', 'E4', 'G4', 'C5']; GD = ['G2', 'D4', 'F4', 'B4']; FM = ['F2', 'C4', 'F4', 'A4']; AM = ['A2', 'C4', 'E4', 'A4']
waltz(37.66, Q2, [CM, GD], 40.12, 0.72, True); tune([('G4', 1.5), ('A4', 0.5), ('G4', 1), ('B4', 1), ('C5', 1), ('D5', 1)], 37.66, Q2, lambda f, d: clarinet(f, d, 0.15), 1.0, 0.2, 40.1)
# ---- fame (40.1-42.9): everyone wants to see: strings take the tune, the band grows ----
waltz(40.11, Q2, [CM, AM, FM], 42.95, 1.0, True, True); tune(UP(SJ[:3], 0) + [('E5', 2), ('D5', 1), ('C5', 1), ('D5', 1)], 40.11, Q2, lambda f, d: violins(f, d, 0.20), 1.0, 0.1, 42.93); tune([('E4', 2), ('G4', 1), ('A4', 2), ('G4', 1), ('F4', 1), ('A4', 1)], 40.11, Q2, lambda f, d: cello(f, d, 0.13), 1.0, -0.25, 42.93); put(strings(['C3', 'G3', 'E4'], 1.25, 0.10, 0.1, 0.2, 1900), 40.11); put(strings(['A2', 'E3', 'C4'], 1.25, 0.11, 0.1, 0.2, 1900), 41.33); put(strings(['F2', 'C3', 'A3'], 0.85, 0.13, 0.1, 0.1, 2000), 42.56)
# ---- back on her wall (42.9-44.3), then the whole world (44.3): full strings, horns, harp ----
put(strings(['G2', 'D3', 'B3', 'F4'], 1.55, 0.18, 0.08, 0.15, 2200), 43.0); line([('B4', 43.0, 0.38), ('C5', 43.42, 0.38), ('D5', 43.84, 0.36), ('E5', 44.24, 0.62)], lambda f, d: violins(f, d, 0.21), 1.0, 0.1); line([('G3', 43.0, 0.75), ('B3', 43.84, 0.9)], lambda f, d: horn(f, d + 0.1, 0.13), 1.0, -0.2)
for j in range(8): put(pizz(hz(['G2', 'D3', 'G3', 'B3'][j % 4]), 0.16, 0.4), 43.0 + 0.205 * j, 1.0, -0.2)
put(swell_cym(1.3, 0.075), 43.62, 1.0, 0.1); [put(harp(hz(nm), 1.9, 0.12), 44.64 + 0.045 * j, 1.0, -0.4 + 0.13 * j) for j, nm in enumerate(['G3', 'C4', 'E4', 'G4', 'C5', 'E5', 'G5'])]
put(strings(['F2', 'C3', 'A3', 'F4'], 0.42, 0.15, 0.1, 0.1, 2400), 44.55); put(strings(['C2', 'C3', 'G3', 'E4', 'G4', 'C5'], 2.1, 0.30, 0.05, 0.9, 3000), 44.95); put(timp(hz('C2'), 0.32, 1.9), 44.95); put(cymbal(0.06, 2.4), 44.95); put(horn(hz('G4'), 1.3, 0.16), 44.95, 1.0, -0.2); put(violins(hz('G5'), 1.02, 0.22), 44.95, 1.0, 0.15)
line([('A5', 46.02, 0.34), ('G5', 46.38, 0.34), ('E5', 46.74, 0.52)], lambda f, d: violins(f, d, 0.17), 1.0, 0.15); put(strings(['F2', 'C3', 'A3', 'C4'], 0.95, 0.17, 0.1, 0.35, 2000), 46.02); put(strings(['G2', 'D3', 'B3', 'F4'], 0.65, 0.13, 0.15, 0.25, 1900), 46.78)
# ---- settle (47.2-49): the smile, on celesta, finally home ----
for nm, at in [('G5', 46.92), ('A5', 47.13), ('G5', 47.28), ('C6', 47.56)]: put(celesta(hz(nm), 1.9, 0.15), at, 1.0, 0.15)
put(strings(['C3', 'G3', 'E4', 'C5'], 1.55, 0.20, 0.12, 1.0, 1700), 47.32); put(harp(hz('C3'), 1.6, 0.20), 47.36, 1.0, -0.2); put(harp(hz('G3'), 1.5, 0.15), 47.46, 1.0, 0.0); put(harp(hz('E4'), 1.4, 0.15), 47.56, 1.0, 0.2); put(pizz(hz('C2'), 0.26, 1.0), 47.36)
music = reverb(music, 1.9, 0.20, seed=3)
MENV = [(0, 1.189), (1.5, 1.122), (4.1, 1.000), (4.9, 1.000), (8.6, 1.000), (9.1, 1.413), (10.6, 1.413), (11.0, 1.122), (12.6, 1.000), (15.6, 1.000), (15.9, 1.259), (17.2, 1.259), (17.5, 1.000), (20.9, 1.000), (21.6, 1.189), (27.0, 1.000), (27.4, 1.259), (30.3, 1.334), (30.6, 1.122), (31.4, 1.334), (32.9, 1.122), (33.6, 0.891), (35.0, 0.891), (35.5, 1.679), (36.3, 1.496), (36.7, 1.189), (37.5, 1.122), (41.8, 1.122), (42.3, 1.259), (43.0, 1.259), (43.6, 1.585), (44.8, 1.413), (45.2, 1.334), (45.9, 1.884), (46.8, 1.995), (47.3, 1.334), (49, 1.259)]   # slow hand on the fader: lifts thin passages, holds the big chords back, opens up after the last word
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
HALL = [(-0.3, 5.0, .8), (4.9, 6.3, 1), (10.9, 12.7, 1), (35.2, 37.7, 1), (40.0, 44.4, 1), (44.2, 48.6, .9)]; bed(room(DUR, 34)[:N], HALL, 0.0060); bed(air(60, 420), HALL, 0.0050, 0.25)
ST = [(8.3, 11.0, 1), (13.8, 15.5, .5), (31.6, 33.6, .5), (37.6, 40.2, 1)]; bed(air(70, 700), ST, 0.0060, -0.35); bed(air(90, 1100), ST, 0.0055, 0.35)
IN = [(6.2, 8.5, .9), (12.6, 14.0, .9), (15.4, 24.9, .8), (27.1, 31.7, .8), (31.5, 33.7, .7)]; bed(air(55, 380), IN, 0.0060, -0.1); bed(crackle(DUR, 1.0, 14, 33)[:N], [(20.6, 24.7, 1)], 0.0045, 0.5)
bed(rain(DUR, 1.0, 35)[:N], [(33.5, 35.5, 1)], 0.0150, 0.0)
amb = reverb(amb, 1.4, 0.15, seed=9)

# ================= MIX =================
voice = load('narration.mp3')[:N]; voice = np.pad(voice, (0, N - len(voice)))
hop = 441; fr = N // hop; rms = np.sqrt((voice[:fr * hop].reshape(fr, hop) ** 2).mean(1))
act = np.clip((20 * np.log10(rms + 1e-6) + 42) / 14, 0, 1); env = np.zeros(fr); y = 0
for i, a in enumerate(act): y += (0.5 if a > y else 0.035) * (a - y); env[i] = y
duckv = np.interp(np.arange(N), np.arange(fr) * hop, env)
def level(x):
    m = x if x.ndim == 1 else x.mean(0); a = np.abs(m); return 20 * np.log10(np.sqrt((m[a > 1e-4] ** 2).mean()) + 1e-9)
v_db = level(voice); m_db = level(music)
music_g = 10 ** ((v_db - 12.5 - m_db) / 20)
fx.y *= 5.0; amb *= 4.0
mix = np.stack([voice, voice]) * 0.95 + music * music_g * (1 - 0.38 * duckv) + fx.y * (1 - 0.42 * duckv) + amb * (1 - 0.25 * duckv)
fo = int(1.0 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')


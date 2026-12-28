# ================= THE GREAT HEDGE OF INDIA: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, in D, over a tanpura-like drone. One short tune wears three coats: a sharp, flattened one for the thorns, a warm
# one on bamboo flute for the people, and a puffed-up fife-and-drum march for the Empire's offices. The storm tears it to bits, and the
# flute has the last word. (Inspired by the sound of Indian instruments; it is not a performance of any particular raga.)
HIP = 0.74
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
def clink(vel=1.0, seed=1):   # two pewter tankards meeting
    r = np.random.default_rng(seed); n = int(0.5 * SR); t = tt(n); x = sum(r.uniform(0.4, 1) * np.sin(2 * np.pi * f * r.uniform(0.98, 1.02) * t) * np.exp(-t * d) for f, d in [(1240, 16), (2110, 20), (3370, 26), (4890, 34)])
    return vel * norm(x + 0.5 * filt(r.standard_normal(n), 1200, 7000) * np.exp(-t * 120)) * np.minimum(1, t / 0.001)
def jingle(vel=1.0, seed=3):   # buckles, a sword hanger, armour plates
    r = np.random.default_rng(seed); n = int(0.22 * SR); t = tt(n); x = np.zeros(n)
    for k in range(5):
        i = int(r.uniform(0, 0.09) * SR); m = n - i; x[i:] += r.uniform(0.3, 1) * np.sin(2 * np.pi * r.uniform(2400, 6200) * t[:m]) * np.exp(-t[:m] * r.uniform(30, 60))
    return vel * norm(x)
def crowd(dur, vel=1.0, seed=8, up=1.0):   # many voices calling out: glottal buzz through moving vowels
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for k in range(26):
        f0 = r.uniform(120, 330) * up; a = r.uniform(-0.6, dur - 0.1); L = r.uniform(0.35, 1.1); e = np.clip((t - a) / 0.08, 0, 1) * np.clip((a + L - t) / 0.25, 0, 1)
        if e.max() <= 0: continue
        fr = f0 * (1 + 0.14 * np.sin(np.pi * np.clip((t - a) / L, 0, 1))) * (1 + 0.012 * np.sin(2 * np.pi * r.uniform(4, 7) * t)); s = 2 * ((np.cumsum(fr) / SR + r.uniform(0, 1)) % 1) - 1; F1, F2 = r.choice([(700, 1150), (520, 1700), (430, 900), (620, 1350)])
        x += (filt(s, F1 * 0.8, F1 * 1.25, 2) + 0.6 * filt(s, F2 * 0.85, F2 * 1.2, 2)) * e * r.uniform(0.3, 1)
    return vel * norm(x + 0.12 * np.abs(x).max() * filt(r.standard_normal(n), 400, 3000))
def wind(dur, vel=1.0, seed=10, f=520):
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = filt(r.standard_normal(n), 120, 900) + 0.5 * filt(r.standard_normal(n), f * 0.92, f * 1.08, 2) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * t + seed)); return vel * norm(x) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.45 * t + seed * 2))
def soft(vel=1.0, seed=8):   # a leather sole on marble
    r = np.random.default_rng(seed); n = int(0.13 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 84 * t) * np.exp(-t * 42) + 0.5 * filt(r.standard_normal(n), 180, 2000) * np.exp(-t * 60))
def scrape(d, vel=1.0, seed=4):   # stone dragged over stone
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); g = 0.5 + 0.5 * np.abs(filt(r.standard_normal(n), 8, 40)) / 0.05; return vel * norm(filt(r.standard_normal(n), 120, 1400) * np.clip(g, 0, 3)) * np.sin(np.pi * t / d) ** 0.6
def slam(vel=1.0, seed=6):   # an iron-barred gate thrown shut, and the lock after it
    r = np.random.default_rng(seed); n = int(1.6 * SR); t = tt(n); x = np.sin(2 * np.pi * np.cumsum(70 * (1 + 1.2 * np.exp(-t * 30))) / SR) * np.exp(-t * 7) + 0.6 * filt(r.standard_normal(n), 200, 3500) * np.exp(-t * 26)
    x += 0.35 * sum(np.sin(2 * np.pi * f * t + k) * np.exp(-t * d) for k, (f, d) in enumerate([(311, 5), (487, 6), (763, 7), (1190, 9), (1874, 12)])); return vel * norm(x) * np.minimum(1, t / 0.0008)
def rattle(d=0.5, vel=1.0, seed=3):   # dry bones settling
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n); at = 0.0
    while at < d - 0.05:
        m = int(0.04 * SR); i = int(at * SR); tm = tt(m); f = r.uniform(700, 1700); x[i:i + m] += r.uniform(0.3, 1) * np.sin(2 * np.pi * f * tm) * np.exp(-tm * 160); at += r.uniform(0.025, 0.09)
    return vel * norm(x)
fx = Bus()
def fade(x, a=0.15, r=0.3): return x * seg(len(x), a, r)
def shaped(x, pts): return x * env_pts(pts, len(x))
def steps(t0, n, dt, vol, pan=0.0, fn=boot, seed=0):
    for j in range(n): fx.add(fn(1.0, seed + j), t0 + dt * j + 0.012 * hsh(j, seed), vol, pan)
def silk(d=0.4, v=1.0, seed=60): return rustle(d, v, seed)
evs = json.load(open('events.json'))
def buzz(d=0.35, vel=1.0):   # a phone vibrating on wood
    n = int(d * SR); t = tt(n); x = np.sin(2 * np.pi * 172 * t) + 0.5 * np.sin(2 * np.pi * 344 * t) + 0.35 * filt(nz(n), 900, 3500) * (np.sin(2 * np.pi * 172 * t) > 0.6); return vel * norm(x) * seg(n, 0.015, 0.03)
def tap(vel=1.0): return vel * norm(thud(1.0, 3, 420)[:int(0.07 * SR)] * seg(int(0.07 * SR), 0.0005, 0.03))
def stampx(vel=1.0): x = np.zeros(int(0.35 * SR)); a = thud(1.0, 4, 105); b = click(1.0, 0.02, 700, 4200); x[:len(a)] += a; x[:len(b)] += 0.4 * b; return vel * norm(x)
def gavel(vel=1.0, seed=2):   # hardwood on a hardwood block
    r = np.random.default_rng(seed); n = int(0.5 * SR); t = tt(n); x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in [(410, 1, 30), (860, .7, 42), (1530, .4, 60), (190, .8, 22)]) + 0.6 * filt(r.standard_normal(n), 800, 6000) * np.exp(-t * 160); return vel * norm(x) * np.minimum(1, t / 0.0006)
def wheels(d, vel=1.0, seed=6): r = np.random.default_rng(seed); n = int(d * SR); return vel * norm(filt(r.standard_normal(n), 120, 900) * (0.6 + 0.4 * np.abs(filt(r.standard_normal(n), 10, 45)) / 0.05).clip(0, 2.5)) * seg(n, 0.2, 0.25)
def claps(d, vel=1.0, seed=5, rate=70):
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n)
    for _ in range(int(rate * d)): i = r.integers(0, max(1, n - 900)); m = 900; x[i:i + m] += r.uniform(0.2, 1) * filt(r.standard_normal(m), 700, 3200) * np.exp(-tt(m) * 260)
    return vel * norm(x) * seg(n, 0.15, 0.4)
def flutter(t0, n, dt, vol, seed=0):
    for j in range(n): fx.add(paper(0.9, 0.22 + 0.1 * hsh(j, seed)), t0 + dt * j + 0.05 * hsh(j, seed + 1), vol * (0.6 + 0.4 * hsh(j, seed + 2)), -0.6 + 1.2 * hsh(j, seed + 3))

def pbell(f, d=4.5, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * m * t + k) * np.exp(-t * q) for k, (m, a, q) in enumerate([(0.5, .55, .6), (1, 1, .8), (1.189, .6, 1.2), (1.5, .35, 1.6), (2, .7, 1.7), (2.52, .25, 2.6), (3.01, .25, 3.2), (4.1, .18, 5)]))) * np.minimum(1, t / 0.003)
def steamhorn(d=1.6, vel=1.0, f=116): n = int(d * SR); t = tt(n); return vel * norm(sum(np.sin(2 * np.pi * f * h * t * (1 + .0008 * np.sin(5 * t))) / h ** .8 for h in (1, 1.5, 2, 3, 4, 5)) + .15 * filt(np.random.default_rng(6).standard_normal(n), 150, 1200)) * np.minimum(1, t / .14) * np.clip((d - t) / .35, 0, 1)
def canvas(d, vel=1.0, seed=4): r = np.random.default_rng(seed); n = int(d * SR); return vel * norm(filt(r.standard_normal(n), 220, 2800) * np.clip(filt(r.standard_normal(n), 5, 16) * 9, 0, 2.4))   # muslin rippling
def steps1(ts, vol, pan=0.0, seed=0): [fx.add(boot(1.0, 340 + seed + j % 9), a, vol * (.8 + .4 * hsh(j, seed)), pan) for j, a in enumerate(ts)]
B = 0.6
W0 = lambda d, seed=21, f=520: fade(wind(d, 1.0, seed, f), 0.12, 0.15)
low = lambda x, f=420: norm(filt(x, 30, f))
def rumble(d, vel=1.0, seed=7, hi=170): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); g = np.clip(0.7 + 6 * filt(r.standard_normal(n), 1, 5), 0.25, 2.2); return vel * norm(filt(r.standard_normal(n), 28, hi) * g + 0.25 * filt(r.standard_normal(n), hi, 900) * g)
def brassy(vel=1.0, seed=1, f=1500):   # a small brass weight set down on a brass pan
    r = np.random.default_rng(seed); n = int(0.6 * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * m * r.uniform(.99, 1.01) * t) * np.exp(-t * q) for m, a, q in ((1, 1, 9), (1.72, .7, 13), (2.61, .5, 18), (3.9, .3, 26))) + .7 * filt(r.standard_normal(n), 900, 6000) * np.exp(-t * 120))
def pickx(vel=1.0, seed=1):   # an iron pick on hard blue ground
    r = np.random.default_rng(seed); n = int(0.32 * SR); t = tt(n); return vel * norm(.7 * np.sin(2 * np.pi * 2650 * r.uniform(.93, 1.07) * t) * np.exp(-t * 26) + filt(r.standard_normal(n), 500, 5000) * np.exp(-t * 70) + .6 * np.sin(2 * np.pi * 130 * t) * np.exp(-t * 34))
gasp = lambda vel=1.0, seed=9: shaped(crowd(0.7, 1.0, seed), [(0, 0), (.12, 1), (.7, 0)]) * vel

def coin(vel=1.0, seed=1):   # a silver rupee
    r = np.random.default_rng(seed); n = int(0.42 * SR); t = tt(n); f = r.uniform(3300, 4100); return vel * norm(sum(a * np.sin(2 * np.pi * f * m * t + k) * np.exp(-t * q) for k, (m, a, q) in enumerate(((1, 1, 13), (1.53, .6, 17), (2.31, .35, 24)))) + .5 * filt(r.standard_normal(n), 2500, 9000) * np.exp(-t * 170))
def clop(vel=1.0, seed=1):   # a hoof on packed earth
    r = np.random.default_rng(seed); n = int(0.16 * SR); t = tt(n); f = r.uniform(150, 190); return vel * norm(np.sin(2 * np.pi * np.cumsum(f * (1 + .7 * np.exp(-t * 60))) / SR) * np.exp(-t * 42) + .5 * filt(r.standard_normal(n), 200, 1800) * np.exp(-t * 60))
def dig(vel=1.0, seed=1):   # a hoe going into dry soil
    r = np.random.default_rng(seed); n = int(0.34 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 88 * t) * np.exp(-t * 30) + .7 * filt(r.standard_normal(n), 300, 3600) * np.exp(-t * 20) * np.minimum(1, t / .004))
def sand(vel=1.0, seed=1): r = np.random.default_rng(seed); n = int(0.17 * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 250, 3200) * np.sin(np.pi * np.clip(t / .17, 0, 1)) ** 1.5 + .5 * np.sin(2 * np.pi * 80 * t) * np.exp(-t * 45))
def sands(t0, n, dt, vol, pan=0.0, seed=0): [fx.add(sand(1.0, seed + j), t0 + dt * j + .012 * hsh(j, seed), vol * (.8 + .4 * hsh(j, seed + 1)), pan + .08 * (-1) ** j) for j in range(n)]
def leaves(d, vel=1.0, seed=3, rate=170): return norm(rustle(d, 1.0, rate, 1200, 7500, seed) + .5 * norm(rustle(d, 1.0, rate * 2, 3000, 9500, seed + 1))) * vel
def bellg(f=1350, vel=1.0, seed=1): r = np.random.default_rng(seed); n = int(0.5 * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * q) for m, a, q in ((1, 1, 9), (1.48, .6, 12), (2.2, .4, 16), (3.1, .2, 24))))   # a small brass bell on a goat or a camel
def bray(vel=1.0):   # a donkey, a long way off
    out = []
    for f0, f1, d, a in ((620, 540, .20, .8), (330, 270, .26, 1), (600, 520, .18, .6), (310, 240, .30, .8)): n = int(d * SR); t = tt(n); f = np.linspace(f0, f1, n) * (1 + .05 * np.sin(2 * np.pi * 34 * t)); s = 2 * ((np.cumsum(f) / SR) % 1) - 1; out.append(a * norm(filt(s, 500, 2300) + .3 * filt(np.random.default_rng(5).standard_normal(n), 800, 3000)) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .5)
    return vel * norm(np.concatenate(out))
def kitecry(vel=1.0): n = int(0.9 * SR); t = tt(n); f = 2700 - 700 * t + 90 * np.sin(2 * np.pi * 17 * t) * np.clip(t / .4, 0, 1); return vel * norm(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * np.clip(t / .9, 0, 1)) ** .8   # a black kite, circling
def bird(vel=1.0, seed=1):
    r = np.random.default_rng(seed); x = np.zeros(int(0.7 * SR)); at = 0.0
    for _ in range(r.integers(3, 6)): d = r.uniform(.05, .10); n = int(d * SR); t = tt(n); f = r.uniform(2300, 3400) * (1 + r.uniform(-.25, .25) * t / d); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d); i = int(at * SR); x[i:i + n] += y[:len(x) - i]; at += d + r.uniform(.02, .07)
    return vel * norm(x)
def thunder(vel=1.0, seed=2): r = np.random.default_rng(seed); n = int(2.2 * SR); t = tt(n); g = np.exp(-t * 1.5) * np.clip(.6 + 5 * filt(r.standard_normal(n), 1, 7), .2, 2); return vel * norm(1.1 * filt(r.standard_normal(n), 30, 160) * g + .5 * filt(r.standard_normal(n), 160, 900) * g * np.exp(-t * 2) + .9 * filt(r.standard_normal(n), 700, 7000) * np.exp(-t * 26))
def crash(vel=1.0, seed=2): r = np.random.default_rng(seed); n = int(0.75 * SR); t = tt(n); return vel * norm(.9 * filt(r.standard_normal(n), 45, 210) * np.exp(-t * 9) + .7 * leaves(0.75, 1.0, seed, 420)[:n] * np.exp(-t * 5) + .35 * filt(r.standard_normal(n), 500, 4200) * np.exp(-t * 13))   # a length of hedge coming down
def saltf(d, vel=1.0, seed=3): r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n + 400); [x.__setitem__(slice(i, i + 300), x[i:i + 300] + r.uniform(.3, 1) * filt(r.standard_normal(300), 5000, 14000) * np.exp(-tt(300) * 900)) for i in r.integers(0, n, int(150 * d))]; return vel * norm(x[:n]) * np.sin(np.pi * np.clip(tt(n) / d, 0, 1)) ** .5   # salt falling
def ging(d, vel=1.0, seed=4): r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n + 9000); [x.__setitem__(slice(i, i + 8000), x[i:i + 8000] + r.uniform(.3, 1) * np.sin(2 * np.pi * r.uniform(3600, 6400) * tt(8000)) * np.exp(-tt(8000) * r.uniform(28, 50))) for i in r.integers(0, n, int(11 * d))]; return vel * norm(x[:n])   # glass bangles
# 1. walking up to the wall of thorns
fx.add(W0(2.5, 21, 470), 0.0, 0.026, -0.2); fx.add(fade(leaves(2.4, 1.0, 31, 120), 0.1, 0.2), 0.0, 0.017, 0.4); sands(0.12, 4, 0.50, 0.026, -0.1, 10); fx.add(silk(0.4, 1.0, 61), 0.5, 0.013, -0.4); [fx.add(bird(1.0, s), a, 0.007, q) for a, s, q in ((0.35, 1, -.6), (1.2, 2, .6))]; fx.add(leaves(0.3, 1.0, 33, 260), 1.45, 0.026, 0.3); fx.add(pluck(1900, 0.16, 0.9, 0.97), 1.70, 0.060, 0.2); fx.add(shaped(hiss(0.3, 1.0), [(0, 0), (.06, 1), (.3, 0)]), 1.74, 0.020)
# 2. from the air
fx.add(W0(1.85, 23, 380), 2.35, 0.034, 0.1); fx.add(kitecry(1.0), 2.95, 0.007, 0.5); fx.add(fade(wheels(1.6, 1.0, 84), 0.2, 0.3), 2.5, 0.010, 0.4); [fx.add(bellg(1250, 1.0, j), 2.6 + .43 * j, 0.004, -0.4) for j in range(4)]
# 3. the lookout; brass telescope pulled open
fx.add(creak(0.35, 1.0, 260, 31), 4.18, 0.012, -0.3); fx.add(bird(1.0, 3), 4.45, 0.007, -0.6); fx.add(shaped(scrape(0.42, 1.0, 14), [(0, 0), (.2, 1), (.42, .2)]), 4.72, 0.018, 0.2); fx.add(brassy(1.0, 41, 2200), 5.08, 0.026, 0.2); fx.add(W0(1.1, 24, 520), 4.12, 0.020)
# 4. the "army"
[fx.add(clop(1.0, 50 + j), 5.26 + 0.17 * j, 0.034 * (1 if j % 2 == 0 else .7), 0.2 - .06 * j) for j in range(7)]; fx.add(bray(1.0), 5.80, 0.013, 0.3); fx.add(silk(0.3, 1.0, 62), 5.5, 0.010)
# 5. pay up
[fx.add(coin(1.0, 60 + j), 7.02 + 0.075 * j, 0.030, 0.1 * (-1) ** j) for j in range(6)]; fx.add(low(thud(1.0, 21, 110), 700), 7.58, 0.130); fx.add(saltf(0.4, 1.0, 6), 7.62, 0.012); fx.add(silk(0.3, 1.0, 63), 7.55, 0.020); [fx.add(brassy(1.0, 44 + j, 1300 + 200 * j), a, 0.012, -0.4) for j, a in enumerate((6.7, 7.9, 8.3))]; fx.add(fade(murmur(2.2, 1.0, 5, 6), 0.2, 0.2), 6.35, 0.007, 0.3); fx.add(silk(0.4, 1.0, 64), 7.95, 0.012)
# 6. the office: a cloth fan creaking overhead, a clock, a map
[fx.add(creak(0.5, 1.0, 150 + 20 * (j % 2), 41 + j), 8.72 + 0.628 * j, 0.012, 0.3 * (-1) ** j) for j in range(3)]; fx.add(shaped(canvas(2.1, 1.0, 5), [(0, .3), (.6, 1), (1.2, .4), (1.8, 1), (2.1, .3)]), 8.62, 0.010); [fx.add(tap(0.8), 8.8 + 0.5 * j, 0.008, 0.6) for j in range(4)]; fx.add(paper(1.0, 0.3), 9.3, 0.018, 0.2); fx.add(tap(1.0), 10.05, 0.020, 0.2); fx.add(fade(murmur(2.1, 1.0, 7, 5), 0.2, 0.2), 8.65, 0.006, 0.4)
# 7. the salt lake: rakes, camel bells
[fx.add(shaped(scrape(0.42, 1.0, 70 + j), [(0, 0), (.15, 1), (.42, 0)]), 10.85 + 0.37 * j, 0.015, [-.5, .4, -.2, .6, 0, -.4][j]) for j in range(6)]; [fx.add(bellg(820 + 90 * (j % 2), 1.0, 5 + j), 10.95 + 0.47 * j, 0.011, 0.1) for j in range(5)]; fx.add(W0(2.3, 26, 600), 10.78, 0.022, -0.2); [fx.add(sand(1.0, 80 + j), 10.9 + .33 * j, 0.014, .2) for j in range(6)]; fx.add(gull(1.0, 0.35), 11.5, 0.004, -0.6)
# 8. coins on the map
[fx.add(coin(1.0, 90 + j), 13.43 + 0.075 * j, 0.026, -0.4) for j in range(4)]; [fx.add(coin(1.0, 100 + j), 13.75 + 0.062 * j, 0.024 + .0012 * j, 0.4) for j in range(13)]; fx.add(paper(1.0, 0.3), 13.12, 0.016)
# 9. planting, and up it grows
[fx.add(dig(1.0, 110 + j), a, 0.036, q) for j, (a, q) in enumerate(((15.36, -.4), (15.62, .3), (15.92, -.2), (16.25, .4), (16.7, -.4), (17.2, .3)))]; fx.add(shaped(leaves(2.3, 1.0, 35, 330), [(0, 0), (1.3, 1), (2.0, .6), (2.3, 0)]), 15.68, 0.046, 0.2); [fx.add(creak(0.3, 1.0, 190 + 35 * j, 51 + j), 15.8 + 0.27 * j, 0.012, .4 * (-1) ** j) for j in range(6)]; fx.add(shaped(whoosh(1.5, 1.0), [(0, 0), (1.1, 1), (1.5, 0)]), 15.75, 0.022, 0.3)
# 10. thorns
fx.add(fade(leaves(2.0, 1.0, 37, 150), 0.1, 0.15), 17.88, 0.026, 0.1); [fx.add(pluck(f, 0.12, 0.9, 0.97), a, 0.020, q) for a, f, q in ((18.02, 2100, -.4), (18.5, 1700, .4), (18.95, 2400, -.2), (19.4, 1900, .3))]; n_ = int(1.2 * SR); fx.add(shaped(norm(filt(np.sin(2 * np.pi * np.cumsum(205 + 14 * np.sin(2 * np.pi * 2.3 * tt(n_))) / SR) ** 3, 150, 2500)), [(0, 0), (.5, 1), (1.2, 0)]), 18.3, 0.006, 0.6)
# 11. trees, a stone wall, a gorge
fx.add(W0(2.15, 27, 420), 19.85, 0.036, -0.1); fx.add(fade(low(waves(2.0, 1.0, 1.7, 16, 900), 900), 0.2, 0.2), 19.9, 0.016, -0.6); fx.add(kitecry(1.0), 20.35, 0.008, -0.4); sands(19.95, 6, 0.33, 0.012, 0.1, 40)
# 12. the line across the map
fx.add(shaped(scrape(2.32, 1.0, 16), [(0, .2), (1.2, 1), (2.32, .5)]), 22.14, 0.010); fx.add(pen(2.3, 1.0, 5), 22.15, 0.016); fx.add(tap(1.0), 22.12, 0.040, -0.3); fx.add(tap(1.0), 24.45, 0.070, 0.3); fx.add(thud(1.0, 23, 210), 24.45, 0.060, 0.3)
# 13. the mounted patrol
[fx.add(clop(1.0, 130 + j), 24.92 + 0.118 * j + 0.018 * (j % 2), 0.040 * (1.15 if j % 4 == 0 else .7), 0.25 * (-1) ** (j // 2)) for j in range(19)]; [fx.add(jingle(1.0, 3 + j), 24.95 + 0.47 * j, 0.011, 0.2 * (-1) ** j) for j in range(5)]; steps1([25.0 + 0.27 * j for j in range(8)], 0.014, 0.5, 7); fx.add(W0(2.3, 28, 500), 24.9, 0.018)
# 14. thousands at work
[fx.add(dig(1.0, 160 + j), 27.26 + 0.2 * j + .05 * hsh(j, 3), 0.032 * (.6 + .5 * hsh(j, 4)), -.7 + 1.4 * hsh(j, 5)) for j in range(9)]; fx.add(fade(leaves(1.75, 1.0, 39, 240), 0.1, 0.15), 27.22, 0.022, 0.3); fx.add(fade(wheels(1.7, 1.0, 85), 0.15, 0.2), 27.24, 0.022, -0.4); fx.add(creak(0.45, 1.0, 170, 61), 27.7, 0.014, -0.4); sands(27.3, 5, 0.34, 0.020, 0.1, 50)
# 15. night: one bag over the top
fx.add(fade(crickets(1.75, 1.0, 2, 4300), 0.1, 0.15), 28.96, 0.012, 0.2); sands(29.05, 2, 0.36, 0.028, -0.2, 60); fx.add(creak(0.2, 1.0, 640, 62), 29.2, 0.006, -0.3); fx.add(shaped(whoosh(0.75, 1.0), [(0, .1), (.35, 1), (.75, .3)]), 29.42, 0.030, 0.3); fx.add(gasp(1.0, 9), 29.70, 0.018, -0.2); fx.add(low(thud(1.0, 25, 95), 600), 30.2, 0.130, 0.15); fx.add(saltf(0.3, 1.0, 8), 30.22, 0.012, 0.15); fx.add(leaves(0.25, 1.0, 41, 260), 30.18, 0.018, 0.3)
# 16. the narrator, walking along it
sands(30.78, 4, 0.50, 0.030, 0.0, 70); fx.add(W0(2.1, 29, 480), 30.66, 0.022, -0.3); fx.add(fade(leaves(2.0, 1.0, 43, 90), 0.1, 0.15), 30.7, 0.011, 0.5); [fx.add(bellg(1500, 1.0, 20 + j), 30.95 + .6 * j, 0.005, -0.6) for j in range(3)]; fx.add(bird(1.0, 5), 31.75, 0.006, 0.6)
# 17. searched at the gate
fx.add(fade(murmur(1.5, 1.0, 11, 7), 0.15, 0.15), 32.76, 0.012, -0.2); fx.add(silk(0.35, 1.0, 65), 32.95, 0.024); fx.add(low(thud(1.0, 26, 150), 900), 33.4, 0.040, 0.2); fx.add(silk(0.3, 1.0, 66), 33.75, 0.022, 0.2); fx.add(tap(1.0), 33.05, 0.024, 0.4); fx.add(bellg(1420, 1.0, 9), 33.6, 0.007, -0.6); fx.add(brassy(1.0, 48, 1400), 33.95, 0.012, 0.3)
# 18-19. a pinch in the pot; supper
fx.add(fade(crackle(2.95, 1.0, 26, 12), 0.1, 0.15), 34.25, 0.013, 0.0); fx.add(fade(bubbles(2.9, 1.0, 16), 0.1, 0.15), 34.25, 0.013, 0.1); fx.add(saltf(0.5, 1.0, 9), 34.80, 0.040, 0.05); fx.add(ging(0.5, 1.0, 4), 34.5, 0.008, 0.3); fx.add(ging(1.5, 1.0, 5), 35.5, 0.007, 0.1); fx.add(fade(murmur(1.8, 1.0, 13, 6), 0.2, 0.2), 35.4, 0.008, -0.2); [fx.add(tap(0.8), a, 0.010, q) for a, q in ((35.8, .5), (36.4, -.5), (36.8, .4))]
# 20. the upkeep book; the money going out
fx.add(pen(1.7, 1.0, 5), 37.22, 0.030, -0.2); [fx.add(coin(1.0, 200 + j), 37.47 + 0.095 * j, 0.016, 0.45) for j in range(13)]; [fx.add(tap(0.8), 37.3 + 0.5 * j, 0.010, 0.6) for j in range(4)]; fx.add(paper(1.0, 0.25), 38.62, 0.018)
# 21. the storm
fx.add(shaped(wind(2.0, 1.0, 33, 700), [(0, .3), (.4, 1), (1.6, 1), (2.0, 0)]), 38.85, 0.085, -0.2); fx.add(shaped(wind(1.9, 1.0, 34, 420), [(0, .2), (.8, 1), (1.9, 0)]), 38.9, 0.060, 0.4); fx.add(thunder(1.0), 39.42, 0.170, 0.2); [fx.add(crash(1.0, 220 + j), 39.62 + 0.17 * j, 0.072 - .005 * j, 0.45 - .1 * j) for j in range(6)]; fx.add(shaped(leaves(1.8, 1.0, 45, 420), [(0, .4), (.7, 1), (1.8, 0)]), 38.95, 0.050, -0.1); [fx.add(creak(0.28, 1.0, 150 + 25 * j, 71 + j), 39.08 + 0.2 * j, 0.020, .3) for j in range(4)]
# 22. the gates stand open
fx.add(shaped(creak(0.75, 1.0, 120, 81), [(0, .4), (.3, 1), (.75, .3)]), 40.68, 0.036, -0.4); fx.add(shaped(creak(0.7, 1.0, 145, 82), [(0, .4), (.3, 1), (.7, .3)]), 40.70, 0.030, 0.4); fx.add(low(thud(1.0, 27, 120), 900), 41.36, 0.044); fx.add(shaped(crowd(1.9, 1.0, 33, 1.25), [(0, 0), (.5, 1), (1.1, .5), (1.9, 0)]), 41.05, 0.017, -0.1); sands(41.05, 8, 0.19, 0.022, -0.3, 90); fx.add(gavel(1.0, 3), 42.06, 0.026, -0.1); fx.add(gavel(1.0, 5), 42.17, 0.012, -0.1); [fx.add(bellg(1300 + 70 * j, 1.0, 30 + j), 41.4 + 0.31 * j, 0.008, 0.4) for j in range(5)]
# 23. a low bank in a field
fx.add(W0(2.6, 35, 450), 42.95, 0.026, 0.1); [fx.add(bird(1.0, s), a, 0.007, q) for a, s, q in ((43.15, 7, .5), (43.9, 8, -.5), (44.75, 9, .4))]; fx.add(fade(leaves(2.4, 1.0, 47, 70), 0.2, 0.4), 43.0, 0.010, -0.2); [fx.add(bellg(1380, 1.0, 40 + j), 43.4 + 0.7 * j, 0.006, -0.5) for j in range(3)]
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.0), (45.15, 1.0), (45.5, 0.0), (45.6, 0.0)]
fx.y *= env_pts(FXENV)

# ================= MUSIC =================
music = np.zeros((2, N))
def put(x, at, gain=1.0, pan=0.0, bus=None):
    bus = music if bus is None else bus
    i = int(round(at * SR)); st = pan_st(x, pan) if x.ndim == 1 else x
    if i < 0: st = st[:, -i:]; i = 0
    L = min(st.shape[1], N - i)
    if L > 0: bus[:, i:i + L] += gain * st[:, :L]
def bassoon(f, dur, vel=0.25):
    n = int((dur + 0.06) * SR); t = tt(n); ph = 2 * np.pi * f * np.cumsum(1 + 0.004 * np.sin(2 * np.pi * 5 * t)) / SR
    x = 0.7 * np.sin(ph) + np.sin(2 * ph) + 0.9 * np.sin(3 * ph) + 0.55 * np.sin(4 * ph) + 0.35 * np.sin(5 * ph) + 0.2 * np.sin(6 * ph) + 0.12 * np.sin(8 * ph)
    return vel * norm(filt(x, 60, 1900, 2)) * np.minimum(1, t / 0.018) * np.clip((dur + 0.06 - t) / 0.06, 0, 1)
def tremolo(notes, dur, vel=0.2, rate=11, bright=1700, att=0.3, rel=0.3): x = strings(notes, dur, vel, att, rel, bright); return x * (0.62 + 0.38 * np.sin(2 * np.pi * rate * tt(len(x))))
def bdrum(vel=1.0):
    n = int(0.6 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(52 * (1 + 1.2 * np.exp(-t * 30))) / SR) * np.exp(-t * 7) + 0.2 * filt(nz(n), 50, 400) * np.exp(-t * 30))
def line(seq, fn, **k):
    for nm, at, d in seq: fn(nm, at, d, **k)
def fiddle(f, dur, vel=0.2, bow=1.0, bright=4200):   # a gut-strung country fiddle: a quick scoop, a biting bow, hardly any vibrato
    n = int((dur + 0.05) * SR); t = tt(n); fr = f * 2 ** (-0.35 * np.exp(-t / 0.018) / 12) * (1 + 0.0035 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - 0.16) / 0.15, 0, 1)); ph = np.cumsum(fr) / SR
    s = (2 * (ph % 1) - 1) + 0.6 * (2 * ((ph * 1.0017 + 0.3) % 1) - 1) + 0.10 * bow * filt(nz(n), 1500, 7000) * (0.4 + np.exp(-t * 25)); x = 0.55 * filt(s, 180, 1000, 2) + 0.5 * filt(s, 380, 620, 2) + 0.35 * filt(s, 1900, 3400, 2) + 0.18 * filt(s, 900, bright, 2)
    return vel * 0.27 * x / (np.sqrt((x ** 2).mean()) + 1e-9) * np.minimum(1, t / 0.012) * (0.72 + 0.28 * np.exp(-t * 9)) * np.clip((dur + 0.05 - t) / 0.05, 0, 1)
def recorder(f, dur, vel=0.2):
    n = int((dur + 0.05) * SR); t = tt(n); ph = 2 * np.pi * np.cumsum(f * (1 - 0.012 * np.exp(-t / 0.02)) * (1 + 0.0028 * np.sin(2 * np.pi * 5 * t) * np.clip((t - 0.2) / 0.2, 0, 1))) / SR
    x = np.sin(ph) + 0.10 * np.sin(2 * ph) + 0.14 * np.sin(3 * ph) + 0.03 * np.sin(5 * ph) + 0.05 * filt(nz(n), 1500, 6000) * (0.5 + 2 * np.exp(-t * 45)); return vel * norm(x) * np.minimum(1, t / 0.02) * np.clip((dur + 0.05 - t) / 0.05, 0, 1)
def lute(f, dur=1.6, vel=0.2): x = pluck(f, dur, 0.30, 0.9955); return vel * norm(filt(x + 0.35 * pluck(f * 2.003, dur, 0.2, 0.992)[:len(x)], 90, 4200, 2)) * seg(len(x), 0.001, 0.25)
def organ(notes, dur, vel=0.2, rel=0.35):   # a small chamber organ: stopped 8 foot, 4 foot, a little chiff
    n = int((dur + rel) * SR); t = tt(n); x = np.zeros(n)
    for nm in notes:
        f = hz(nm); x += np.sin(2 * np.pi * f * t) + 0.16 * np.sin(2 * np.pi * 3 * f * t) + 0.42 * np.sin(2 * np.pi * 2.001 * f * t) + 0.10 * np.sin(2 * np.pi * 4 * f * t) + 0.10 * filt(nz(n), f * 2, f * 6, 2) * np.exp(-t * 40)
    return vel * norm(x) * np.minimum(1, t / 0.05) * np.clip((dur + rel - t) / rel, 0, 1)
def tabor(vel=1.0, hi=False, seed=1):   # a small rope drum with a gut snare
    n = int(0.28 * SR); t = tt(n); f = 190 if hi else 118; return vel * norm(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 50))) / SR) * np.exp(-t * 17) + 0.35 * filt(nz(n), 900, 5000) * np.exp(-t * 38)) * np.minimum(1, t / 0.0015)
def field(vel=1.0):   # the deep side drum of a marching company
    n = int(0.45 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(98 * (1 + 0.6 * np.exp(-t * 40))) / SR) * np.exp(-t * 11) + 0.5 * filt(nz(n), 500, 4200) * np.exp(-t * 26)) * np.minimum(1, t / 0.0015)
def voices(notes, dur, vel=0.2, att=0.12, rel=0.35, vowel='o', n_v=4, seed=1):   # low voices in unison: a soft buzz through two vowel resonances, each singer a little off the others
    r = np.random.default_rng(seed); n = int((dur + rel) * SR); t = tt(n); x = np.zeros(n); F1, F2 = {'o': (430, 820), 'a': (680, 1120), 'u': (330, 700), 'e': (440, 1750)}[vowel]
    for nm in notes:
        f = hz(nm) if isinstance(nm, str) else nm; s = np.zeros(n)
        for _ in range(n_v): fr = f * (1 + r.normal(0, 0.003)) * (1 + 0.005 * np.sin(2 * np.pi * r.uniform(4.6, 5.6) * t + r.uniform(0, 6)) * np.clip((t - 0.15) / 0.3, 0, 1)) * (1 - 0.02 * np.exp(-t / 0.05)); s += 2 * ((np.cumsum(fr) / SR + r.random()) % 1) - 1
        x += 0.5 * filt(s, None, 380, 2) + filt(s, F1 * 0.75, F1 * 1.3, 2) + 0.5 * filt(s, F2 * 0.85, F2 * 1.18, 2) + 0.10 * filt(s, 2200, 3100, 2)
    return vel * norm(x) * np.minimum(1, t / att) * np.clip((dur + rel - t) / rel, 0, 1)
def frame(vel=1.0, seed=1):   # a big goatskin frame drum
    r = np.random.default_rng(seed); n = int(0.6 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(76 * (1 + 0.5 * np.exp(-t * 34))) / SR) * np.exp(-t * 8) + 0.25 * filt(r.standard_normal(n), 200, 2200) * np.exp(-t * 34)) * np.minimum(1, t / 0.0015)
def chant(seq, t0, vel=0.2, vowel='o', octs=(0,), pan=0.0):
    at = t0
    for j, (nm, d) in enumerate(seq):
        if nm: put(voices([hz(nm) * 2 ** o for o in octs], d * 0.96, vel, 0.07, 0.16, vowel, 4, 200 + j), at, 1.0, pan)
        at += d
low = lambda ch, at, d, v=0.2, vw='o', a=0.15, r=0.4: put(voices(ch, d, v, a, r, vw, 3, int(at * 7)), at)
org = lambda ch, at, d, v=0.12, r=0.4: put(organ(ch, d, v, r), at)
def wood(f, dur=0.9, vel=0.25):   # phone A: a soft mallet tone
    n = int(dur * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.32 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 26) + 0.12 * np.sin(2 * np.pi * 9.2 * f * t) * np.exp(-t * 60)) * np.minimum(1, t / 0.0015)
def chip(f, dur=0.4, vel=0.2):   # phone B: a rounded electronic tone
    n = int(dur * SR); t = tt(n); x = sum(np.sin(2 * np.pi * f * h * t) / h * np.exp(-t * (3 + 2.4 * h)) for h in (1, 3, 5, 7)) + 0.4 * np.sin(2 * np.pi * 2.003 * f * t) * np.exp(-t * 9); return vel * norm(x) * seg(n, 0.003, 0.08)
def syn(f, dur=0.16, vel=0.2, cut=900):   # a muted, plucked bass synth for the pulse
    n = int(dur * SR); t = tt(n); x = 2 * ((f * t) % 1) - 1 + 0.7 * (2 * ((f * 1.004 * t) % 1) - 1); d = filt(x, 40, cut * 0.4, 2); b = filt(x, 40, cut * 2.2, 2); return vel * norm(d + b * np.exp(-t * 28)) * seg(n, 0.002, 0.05)
def hat(vel=0.1, dur=0.05): n = int(dur * SR); return vel * norm(filt(nz(n), 6000, 14000)) * np.exp(-tt(n) * 80)
def kick(vel=0.4): n = int(0.32 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(47 * (1 + 2.2 * np.exp(-t * 45))) / SR) * np.exp(-t * 12)) * np.minimum(1, t / 0.001)
def snap(vel=0.2): n = int(0.16 * SR); t = tt(n); return vel * norm(filt(nz(n), 900, 7000) * np.exp(-t * 34) + 0.5 * np.sin(2 * np.pi * 210 * t) * np.exp(-t * 40))
S16 = 0.125
def pulse(t0, t1, roots, vel=0.2, cut=900, pat=(1, 0, .6, .6, 1, 0, .6, .8), dr=0, hats=0.05):   # roots: one per half-bar (1 s)
    j = 0
    while t0 + j * S16 < t1 - 0.02:
        at = t0 + j * S16; r = roots[min(len(roots) - 1, j // 8)]; g = pat[j % 8]
        if g: put(syn(hz(r), 0.17, vel * g, cut), at)
        if dr and j % 4 == 0: put(kick(0.34 * dr), at)
        if dr and j % 8 == 4: put(snap(0.13 * dr), at, 1.0, 0.1)
        if hats and j % 2: put(hat(hats * (1.3 if j % 4 == 2 else 0.8)), at, 1.0, 0.25)
        j += 1
FIG = ['E5', 'G5', 'B4', 'F#5', 'D5']   # the figure
def fig(at, fn, notes=FIG, dt=0.125, vel=0.2, pan=0.0, tr=0, rhythm=(0, 1, 2, 4, 5)):
    for nm, r in zip(notes, rhythm): put(fn(hz(nm) * 2 ** (tr / 12), vel=vel), at + r * dt, 1.0, pan)
st = lambda ch, at, d, v=0.2, a=0.08, r=0.25, b=1500: put(strings(ch, d + r, v, a, r, b), at)

def cel(seq, t0, vel=0.22, bt=0.36, pan=0.1):
    for q, b, v in seq: put(celesta(hz(q), 2.2, vel * v), t0 + b * bt, 1.0, pan)
def pn(seq, t0, vel=0.3, bt=0.5, pan=0.0, dur=2.6):
    for q, b, v in seq: put(piano(hz(q), dur, vel * v), t0 + b * bt, 1.0, pan)
def fd(seq, t0, vel=0.12, bt=0.5, pan=0.15):
    for q, b, d in seq: put(fiddle(hz(q), d * bt, vel), t0 + b * bt, 1.0, pan)
def hn(seq, t0, vel=0.2, bt=0.5, pan=-0.1):
    for q, b, d in seq: put(horn(hz(q), d * bt, vel), t0 + b * bt, 1.0, pan)
def ost(t0, t1, roots, step=0.15, vel=0.2, grow=0.0, pat=(0, 12, 7, 12), cut=1500):   # short, biting low strings
    j = 0
    while t0 + j * step < t1 - 0.03:
        a = t0 + j * step; r = roots[min(len(roots) - 1, int((a - t0) / (t1 - t0) * len(roots)))]; put(filt(strings([hz(r) * 2 ** (pat[j % len(pat)] / 12)], step * 1.5, 1.0, 0.012, 0.07, cut), 40, cut * 2), a, vel * (1 + grow * (a - t0) / (t1 - t0)) * (1 if j % 4 == 0 else .72), 0.12 * (-1) ** j); j += 1
def hrp(seq, t0, dt, vel=0.19, dur=1.5): [put(harp(hz(q), dur, vel), t0 + dt * j, 1.0, -0.45 + 0.9 * j / max(1, len(seq) - 1)) for j, q in enumerate(seq)]
def tune(fn, seq, t0, vel, bt=B, pan=0.0, tr=1.0, leg=0.92):
    for q, b, d in seq: put(fn(hz(q) * tr, d * bt * leg, vel), t0 + b * bt, 1.0, pan)
def deep(ts, vel): [put(field(vel), a) for a in ts]
def cut(seq, a, b): return [(q, s - a, min(d, b - s)) for q, s, d in seq if a <= s < b]
def vln(f, d, v=0.2): return strings([f, f * 1.0], d + 0.12, v, 0.05, 0.16, 4600)
def sq(ch, t0, d, v=0.2, a=0.1, r=0.3, b=1800): st(ch, t0, d, v, a, r, b)
def arp(chs, t0, step, vel=0.2, fn=pizz, pan=0.25):   # broken chords: one list of notes per chord
    j = 0
    for c in chs:
        for q in c: put(fn(hz(q), vel=vel * (1.15 if j % 4 == 0 else .85)), t0 + j * step, 1.0, pan * (-1) ** j); j += 1
wh = lambda f, d, v=0.1: recorder(f, d, v)
def clar(f, d, v=0.2):   # a clarinet: odd partials, a soft tongue, a little warmth
    n = int((d + 0.05) * SR); t = tt(n); ph = 2 * np.pi * f * np.cumsum(1 + 0.0025 * np.sin(2 * np.pi * 4.8 * t) * np.clip((t - .22) / .2, 0, 1)) / SR
    x = np.sin(ph) + .10 * np.sin(2 * ph) + .46 * np.sin(3 * ph) + .05 * np.sin(4 * ph) + .24 * np.sin(5 * ph) + .13 * np.sin(7 * ph) + .06 * np.sin(9 * ph) + .02 * filt(np.random.default_rng(3).standard_normal(n), 1500, 5000)
    return v * norm(filt(x, 80, 4200, 2)) * np.minimum(1, t / .016) * (.8 + .2 * np.exp(-t * 8)) * np.clip((d + .05 - t) / .05, 0, 1)
def mar(f, v=0.2, d=0.7): n = int(d * SR); t = tt(n); return v * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + .34 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 17) + .12 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 40)) * np.minimum(1, t / .002)
def bsn(f, d, v=0.2): return bassoon(f, d, v)
def pz(seq, t0, vel=0.3, bt=0.5, pan=-0.1): [put(pizz(hz(q), vel=vel * v), t0 + b * bt, 1.0, pan) for q, b, v in seq]
def creep(t0, n, bt, roots, vel=0.30, wbv=0.10, off=True):   # tiptoe: bass, then two light plucks above it, with a dry tick on the off-beats
    for j in range(n):
        r = roots[min(len(roots) - 1, j * len(roots) // n)]; put(pizz(hz(r) * (1 if j % 2 == 0 else 1.4983), vel=vel * (1 if j % 2 == 0 else .78)), t0 + j * bt, 1.0, -0.15)
        if off: put(woodblock(wbv, 1150 if j % 2 else 900), t0 + (j + .5) * bt, 1.0, 0.35)
def stab(ch, at, vel=0.3): [put(pizz(hz(q), vel=vel), at, 1.0, -0.3 + .2 * k) for k, q in enumerate(ch)]

def sitar(f, d=1.4, v=0.2, bend=0.0, seed=1):   # a long-necked lute with a buzzing bridge: bright partials that bloom and then slide down as the string settles
    n = int(d * SR); t = tt(n); ph = np.cumsum(f * 2 ** ((bend * np.clip(1 - t / .11, 0, 1) - .12 * np.exp(-t / .012)) / 12)) / SR; x = np.zeros(n)
    for k in range(1, 26):
        if f * k > 9500: break
        x += np.sin(2 * np.pi * k * ph + k * .7) * (.9 / k ** .55) * np.exp(-t * (1.5 + .22 * k)) * (.35 + .65 * np.exp(-((k - (15 * np.exp(-t * 3.2) + 2)) / 5.0) ** 2))
    return v * norm(filt(x, 120, 7200, 2)) * seg(n, .0015, .12)
def symp(f, d=1.8, v=0.05): n = int(d * SR); t = tt(n); return v * norm(sum(np.sin(2 * np.pi * f * m * t) * np.exp(-t * 2.2) for m in (1, 1.5, 2, 3))) * np.minimum(1, t / .06)
def sit(seq, t0, vel=0.25, bt=0.3, pan=-0.2, bend=0.0): [put(sitar(hz(q) if isinstance(q, str) else q, max(.5, d * bt * 2.2), vel, bend if j % 3 == 2 else 0), t0 + b * bt, 1.0, pan) for j, (q, b, d) in enumerate(seq)]
def tanp(t0, t1, vel=0.10, step=0.52):   # the drone: fifth, tonic, tonic, low tonic, over and over
    j = 0
    while t0 + j * step < t1 - .1: q = ['A2', 'D3', 'D3', 'D2'][j % 4]; d = min(3.2, t1 + .5 - t0 - j * step); put(sitar(hz(q), d, vel * (1.2 if j % 4 == 3 else 1)) * np.minimum(1, tt(int(d * SR)) / .03), t0 + j * step, 1.0, [-.3, 0, .15, .3][j % 4]); j += 1
def ban(seq, t0, bt=0.36, vel=0.2, pan=0.12, vib=1.0):   # a bamboo flute: one breath, sliding from note to note
    T1 = max(b + d for q, b, d in seq) * bt; n = int((T1 + .12) * SR); t = tt(n); fr = np.zeros(n); g = np.zeros(n)
    for q, b, d in seq: i = int(b * bt * SR); fr[i:] = np.log2(hz(q)); g[i:int(min(n, (b + d) * bt * SR))] = 1; k = min(n - i, int(.03 * SR)); g[i:i + k] *= np.linspace(.62, 1, k)
    w = np.hanning(int(.055 * SR)); w /= w.sum(); fr = np.convolve(np.pad(fr, (len(w), len(w)), 'edge'), w, 'same')[len(w):-len(w)]; w2 = np.hanning(int(.035 * SR)); w2 /= w2.sum(); g = np.convolve(g, w2, 'same')
    f = 2 ** (fr + vib * .006 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - .25) / .3, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; r = np.random.default_rng(12); x = np.sin(ph) + .22 * np.sin(2 * ph) + .10 * np.sin(3 * ph) + .03 * np.sin(4 * ph); br = filt(r.standard_normal(n), 900, 5200)
    put(vel * norm(x + .10 * br / (np.abs(br).max() + 1e-9) * 3) * g, t0, 1.0, pan)
def tna(vel=0.2, f=293.7): n = int(0.32 * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * q) for m, a, q in ((1, .5, 15), (2, 1, 17), (3, .5, 24), (4.02, .25, 34))) + .35 * filt(nz(n), 1500, 7000) * np.exp(-t * 180))
def tge(vel=0.2): n = int(0.42 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(82 + 34 * np.clip(t / .16, 0, 1) - 20 * np.clip((t - .16) / .2, 0, 1)) / SR) * np.exp(-t * 7.5) + .15 * filt(nz(n), 200, 1500) * np.exp(-t * 80))
def tte(vel=0.2): n = int(0.07 * SR); t = tt(n); return vel * norm(filt(nz(n), 500, 4200) * np.exp(-t * 90) + .4 * np.sin(2 * np.pi * 420 * t) * np.exp(-t * 70))
def tb(t0, t1, step, pat='D.tnDntn', vel=0.2):   # hand drums: D both hands, n ringing rim, t dry tap, g bass alone, . rest
    j = 0
    while t0 + j * step < t1 - .03:
        c = pat[j % len(pat)]; a = t0 + j * step; w = vel * (1.15 if j % len(pat) == 0 else .85 + .15 * hsh(j, 2))
        if c in 'Dg': put(tge(w * 1.15), a, 1.0, -.12)
        if c in 'Dn': put(tna(w * .75), a, 1.0, .18)
        if c == 't': put(tte(w * .5), a, 1.0, .22)
        j += 1
def harmo(ch, t0, d, vel=0.12):   # a hand-pumped reed organ
    n = int((d + .15) * SR); t = tt(n); x = np.zeros(n)
    for q in ch: f = hz(q); x += (2 * ((f * t) % 1) - 1) + .8 * (2 * ((f * 1.0035 * t) % 1) - 1) + .35 * np.sin(2 * np.pi * 2 * f * t)
    put(vel * norm(filt(x, 130, 2300, 2)) * np.minimum(1, t / .07) * np.clip((d + .15 - t) / .15, 0, 1) * (1 + .06 * np.sin(2 * np.pi * 1.7 * t)), t0, 1.0, -.1)
# ---- the tune (4.5 beats) and its answer, in the three coats
TW = [('D5', 0, .5), ('E5', .5, .5), ('F#5', 1, 1), ('E5', 2, .5), ('C5', 2.5, .5), ('D5', 3, 1.5)]        # warm
TT = [('D4', 0, .5), ('D#4', .5, .5), ('F#4', 1, 1), ('D#4', 2, .5), ('C#4', 2.5, .5), ('D4', 3, 1.5)]      # thorny
TD = [('D4', 0, .5), ('E4', .5, .5), ('F4', 1, 1), ('E4', 2, .5), ('C4', 2.5, .5), ('D4', 3, 1.5)]          # dark
AW = [('A4', 0, .5), ('B4', .5, .5), ('D5', 1, .5), ('B4', 1.5, .5), ('A4', 2, 1), ('F#4', 3, .5), ('E4', 3.5, .5), ('D4', 4, 1.4)]
oc = lambda seq, k: [(q[:-1] + str(int(q[-1]) + k), b, d) for q, b, d in seq]
# 1. a wall of thorns
tanp(0.0, 4.1, 0.15, 0.46); put(boom(2.2, 0.55, 58, 36), 0.02); sit(TT, 0.10, 0.44, 0.335, -0.15, -1.0); st(['D2', 'A2', 'D3'], 0.05, 2.1, 0.20, 0.5, 0.2, 1200); tb(0.44, 1.62, 0.1675, 'D.t.n.tD', 0.20); [put(sitar(hz(q), .8, .30), 1.70, 1.0, .2) for q in ('D#5', 'A5')]; put(timp(hz('D2') * 2, .34), 1.70); put(tremolo(['D#5', 'A4'], .55, .10, 14, 3600, .02, .3), 1.72)
# 2. it runs to the horizon
sq(['D2', 'A2', 'D3', 'F#3', 'A3'], 2.38, 1.62, 0.34, 0.14, 0.25, 2200); ban(TW, 2.46, 0.36, 0.36); tune(horn, [('D3', 0, 2), ('C4', 2, 1), ('D4', 3, 1.4)], 2.44, 0.26, 0.36, -0.2); hrp(['D3', 'A3', 'D4', 'F#4', 'A4', 'D5'], 2.40, 0.05, 0.17); [put(frame(g, 2), a) for a, g in ((2.40, .5), (3.12, .34), (3.48, .42), (3.84, .3))]; put(swell_cym(0.5, 0.10), 1.95)
# 3. "and it wasn't built to stop..."
tb(4.13, 5.18, 0.134, 'D.tnt.nt', 0.24); sit([('D3', 0, 1), ('A3', 1, 1), ('C4', 2, 1), ('A3', 3, 1), ('D3', 4, 1), ('A3', 5, 1), ('C4', 6, 1), ('B3', 7, 1)], 4.13, 0.26, 0.134, 0.15); tune(bassoon, [('D3', 0, .7), ('F#3', 1, .7), ('A3', 2, .7), ('G#3', 3, .9)], 4.14, 0.24, 0.268, -0.2)
# 4. "...an invading army": a bugle call, and then a donkey
[put(brass([hz(q)], d, 0.36, .02, .05, 3200), a, 1.0, -.1) for q, a, d in (('A4', 5.22, .09), ('A4', 5.34, .09), ('D5', 5.46, .26))]; [put(tabor(.12, j % 2 == 1, j), 5.21 + .06 * j, 1.0, .25) for j in range(8)]; put(bassoon(hz('D3'), .15, .30), 5.86, 1.0, -.2); put(bassoon(hz('A2'), .15, .30), 6.02, 1.0, -.2); put(bassoon(hz('D2') * 1.0, .24, .32), 6.16, 1.0, -.2); [put(woodblock(.12, 900 - 200 * (j % 2)), 5.78 + .13 * j, 1.0, .3) for j in range(4)]
# 5. it was built to tax salt
creep(6.36, 8, 0.275, ['D2', 'D2', 'A#1', 'A1'], 0.42, 0.08); sit(TT, 6.40, 0.34, 0.262, 0.12, -1.0); st(['D3', 'F3', 'A3'], 6.36, 1.15, 0.12, 0.3, 0.1, 1200); put(timp(hz('A#1') * 2, 0.5), 7.58); sq(['A#1', 'F2', 'D3', 'F3'], 7.58, 0.5, 0.26, 0.04, 0.1, 1500); sq(['A1', 'E2', 'C#3', 'G3'], 8.10, 0.42, 0.24, 0.05, 0.08, 1600)
# 6. the offices of the Empire: far too much pomp
M = 0.272; ch = [['D2', 'A2', 'F#3', 'D4'], ['A2', 'E3', 'C#4'], ['B2', 'F#3', 'D4'], ['F#2', 'A2', 'D4'], ['G2', 'D3', 'B3', 'G4'], ['A2', 'E3', 'C#4', 'G4'], ['D2', 'A2', 'F#3', 'D4'], ['A2', 'E3', 'C#4']]
[put(brass(c, 0.16, 0.36 if j % 2 == 0 else 0.27, 0.02, 0.06, 2300), 8.61 + M * j) for j, c in enumerate(ch)]; [put(tabor(0.14 * (1.3 if j % 2 == 0 else .7), j % 4 == 3, j), 8.61 + M / 2 * j, 1.0, 0.25) for j in range(16)]; tune(wh, [('D5', 0, .5), ('E5', .5, .5), ('F#5', 1, 1), ('E5', 2, .5), ('C#5', 2.5, .5), ('D5', 3, 1), ('B5', 4, .5), ('A5', 4.5, .5), ('G5', 5, .5), ('E5', 5.5, .5), ('D5', 6, 1), ('A5', 7, .8)], 8.61, 0.15, M, 0.3); tune(bassoon, [('D3', 0, .6), ('A2', 1, .6), ('B2', 2, .6), ('F#2', 3, .6), ('G2', 4, .6), ('A2', 5, .6), ('D3', 6, .6), ('A2', 7, .6)], 8.61, 0.24, M, -0.2); [put(bdrum(0.36), 8.61 + 2 * M * j) for j in range(4)]
# 7. white salt, long roads
tanp(10.80, 13.0, 0.10, 0.56); tb(10.80, 13.02, 0.140, 'D.nnt.nnD.nnt.gg', 0.27); arpS = [['D3', 'A3', 'D4', 'F#4'], ['C3', 'G3', 'C4', 'E4'], ['G2', 'D3', 'B3', 'D4'], ['D3', 'A3', 'D4', 'A3']]; [put(sitar(hz(q), .8, .22), 10.80 + .14 * (4 * i + j), 1.0, -.3 + .15 * j) for i, c in enumerate(arpS) for j, q in enumerate(c)]; ban(TW, 10.84, 0.275, 0.32); ban([('A5', 0, .5), ('G5', .5, .5), ('F#5', 1, .5), ('E5', 1.5, .5), ('D5', 2, 1.6)], 12.12, 0.25, 0.30); st(['D3', 'A3'], 10.80, 0.55, 0.14, 0.1, 0.1, 1500); st(['C3', 'G3'], 11.36, 0.55, 0.14, 0.1, 0.1, 1500); st(['G2', 'D3', 'B3'], 11.92, 0.55, 0.14, 0.1, 0.1, 1500); st(['D3', 'A3'], 12.48, 0.5, 0.14, 0.1, 0.1, 1500)
# 8. two sides of a line, two prices
ost(13.06, 15.20, ['D2', 'D2', 'A#1', 'A1'], 0.134, 0.24, 0.6, (0, 12, 0, 13), 1500); [put(mar(hz(q), .18), 13.43 + .075 * j, 1.0, -.4) for j, q in enumerate(['D4', 'F4', 'A4', 'D5'])]; [put(mar(hz(q), .15 + .007 * j), 13.75 + .062 * j, 1.0, .4) for j, q in enumerate(['D4', 'E4', 'F4', 'G4', 'A4', 'A#4', 'C5', 'C#5', 'D5', 'E5', 'F5', 'G5', 'A5'])]; put(brass(['A1', 'E2', 'C#3', 'G3', 'A#3'], 0.55, 0.42, 0.04, 0.12, 1900), 14.58); put(timp(hz('A2'), .42), 14.58); put(swell_cym(0.6, 0.14), 14.62)
# 9. up it goes
ost(15.26, 17.0, ['D2', 'F2', 'G2', 'A2'], 0.109, 0.30, 0.7, (0, 12, 7, 12), 1900); sit(oc(TD, 0), 15.30, 0.32, 0.36, -0.2); tune(horn, oc(TD, 0), 15.30, 0.30, 0.36, 0.1); tb(15.26, 17.0, 0.109, 'DtntDtnn', 0.26); [put(harp(hz(q), 1.0, .14 + .008 * j), 15.95 + .085 * j, 1.0, -.4 + .07 * j) for j, q in enumerate(['D3', 'F3', 'G3', 'A3', 'C4', 'D4', 'F4', 'G4', 'A4', 'C5', 'D5', 'F5'])]; put(swell_cym(1.0, 0.24), 16.0); put(brass(['D2', 'A2', 'D3', 'F#3', 'A3', 'D4'], 0.62, 0.62, 0.03, 0.2, 2700), 17.02); put(timp(hz('D2') * 2, .6), 17.02); put(cymbal(.18, 1.6), 17.02); sq(['D2', 'A2', 'F#3', 'D4', 'A4'], 17.02, .72, .38, .04, .14, 2400)
# 10. mind your fingers
tanp(17.86, 19.8, 0.11, 0.5); [put(pizz(hz(q), vel=v), 17.92 + .125 * j, 1.0, .35 * (-1) ** j) for j, (q, v) in enumerate((('D5', .3), ('D#5', .2), ('A5', .3), ('D#5', .2), ('F#5', .28), ('D#5', .2), ('C#5', .28), ('D5', .2), ('A4', .3), ('A#4', .2), ('D5', .28), ('D#5', .2), ('F#5', .3), ('A5', .24), ('A#5', .3)))]; ban([('D4', 0, 2), ('D#4', 2, 1), ('C#4', 3, 1), ('D4', 4, 1.4)], 17.95, 0.33, 0.24); st(['D2', 'A2'], 17.86, 1.8, 0.15, 0.3, 0.15, 1000)
# 11. over the hills
sq(['G2', 'D3', 'B3', 'G4'], 19.90, 0.98, 0.34, 0.12, 0.15, 2200); sq(['A2', 'E3', 'C#4', 'A4'], 20.90, 1.0, 0.36, 0.10, 0.12, 2300); tune(horn, [('D4', 0, 1), ('G4', 1, 1), ('B4', 2, 1.5), ('A4', 3.5, .5), ('E4', 4, 1), ('A4', 5, 1), ('C#5', 6, 1.7)], 19.92, 0.42, 0.262, -0.15); hrp(['G3', 'B3', 'D4', 'G4', 'B4', 'D5', 'G5'], 19.94, 0.055, 0.18); hrp(['A3', 'C#4', 'E4', 'A4', 'C#5', 'E5', 'A5'], 20.94, 0.055, 0.18); [put(frame(g, 3), a) for a, g in ((19.90, .42), (20.42, .26), (20.90, .44), (21.42, .28), (21.68, .3))]
# 12. a line across a continent
ost(21.98, 24.42, ['D2', 'D2', 'F2', 'G2', 'A2', 'A#2'], 0.1025, 0.26, 1.0, (0, 12, 7, 12, 0, 12, 10, 12), 1900); [put(sitar(hz(q), .5, .17 + .006 * j), 22.18 + .1025 * j, 1.0, -.45 + .04 * j) for j, q in enumerate(['D4', 'A3', 'D4', 'E4', 'F4', 'E4', 'F4', 'G4', 'A4', 'G4', 'A4', 'C5', 'A4', 'C5', 'D5', 'C5', 'D5', 'E5', 'F5', 'E5', 'F5', 'G5'])]; tb(21.98, 24.42, 0.1025, 'D.tnt.nn', 0.24); put(swell_cym(1.1, 0.22), 23.32); put(brass(['A2', 'E3', 'A3', 'C#4'], .5, .34, .3, .06, 2100), 23.9); put(brass(['D2', 'A2', 'D3', 'F#3', 'A3', 'D4'], 0.40, 0.58, 0.02, 0.1, 2700), 24.45); put(timp(hz('D2') * 2, .55), 24.45)
# 13. the patrol rides: the tune at full stretch, half India and half barracks
R = 0.255; tb(24.92, 27.18, R / 2, 'D.nDntDnD.nDnnDn', 0.32); tune(horn, oc(TW, -1), 24.92, 0.50, R, -0.15); tune(vln, TW, 24.92, 0.36, R, 0.15); sq(['D2', 'A2', 'F#3'], 24.90, .72, .30, .05, .08, 2100); sq(['C2', 'G2', 'E3'], 25.62, .42, .30, .05, .08, 2100); sq(['D2', 'A2', 'F#3'], 26.06, .30, .28, .05, .06, 2100); sq(['G2', 'D3', 'B3'], 26.32, .42, .32, .05, .08, 2200); sq(['A2', 'E3', 'C#4'], 26.76, .40, .32, .05, .08, 2200); tune(horn, [('B4', 0, .5), ('A4', .5, .5), ('G4', 1, .5), ('B4', 1.5, .5), ('A4', 2, 1.5)], 26.24, 0.46, R, -0.15); tune(wh, [('D6', 0, .5), ('C6', .5, .5), ('B5', 1, .5), ('D6', 1.5, .5), ('C#6', 2, 1.4)], 26.24, 0.12, R, 0.3); [put(field(.24 if j % 2 == 0 else .16), 24.92 + R * j) for j in range(9)]
# 14. work
[put(frame(.55 if j % 2 == 0 else .34, 4), 27.22 + .29 * j) for j in range(6)]; chant([('D3', .29), ('F3', .29), ('E3', .29), ('C3', .29), ('D3', .52)], 27.22, 0.40, 'a', (0, 1), -0.05); sit([('D3', 0, 1), ('D3', 1, 1), ('C3', 2, 1), ('D3', 3, 1)], 27.36, 0.26, 0.29, 0.25); st(['D2', 'A2'], 27.22, 1.6, 0.18, 0.1, 0.12, 1100)
# 15. after dark
creep(29.02, 4, 0.30, ['D2', 'A#1'], 0.34, 0.06); put(tremolo(['D4', 'D#4'], 1.15, 0.12, 12, 2200, .3, .04), 29.02); [put(harp(hz(q), .5, .15), 29.44 + .07 * j, 1.0, .5 - .1 * j) for j, q in enumerate(['A5', 'F#5', 'D#5', 'D5', 'A4', 'F#4', 'D#4', 'D4', 'A3', 'F#3'])]; put(timp(hz('D2') * 2, .42), 30.2); put(bassoon(hz('D#3'), .10, .26), 30.36, 1.0, -.2); put(bassoon(hz('D3'), .18, .28), 30.49, 1.0, -.2)
# 16. imagine
tanp(30.70, 32.7, 0.09, 0.52); tb(30.70, 32.74, 0.128, 'D.t.n.t.D.tnn.t.', 0.24); [put(sitar(hz(q), .7, .18), 30.70 + .128 * j, 1.0, .25 * (-1) ** j) for j, q in enumerate(['D3', 'A3', 'D4', 'A3', 'F#4', 'A3', 'D4', 'A3', 'C3', 'G3', 'E4', 'G3', 'G2', 'D3', 'B3', 'D3'])]; ban(AW, 30.86, 0.33, 0.24); st(['D3', 'F#3', 'A3'], 30.70, 1.0, 0.13, 0.2, 0.1, 1500); st(['C3', 'E3', 'G3'], 31.72, .5, 0.13, 0.1, 0.1, 1500); st(['G2', 'D3', 'B3'], 32.23, .48, 0.13, 0.1, 0.1, 1500)
# 17. open your bags
q = 0.248; [put(brass(c, .11, .24, .02, .05, 1900), 32.78 + q * j) for j, c in enumerate((['D2', 'A2', 'F3'], ['A2', 'E3'], ['D2', 'A2', 'F3'], ['A2', 'E3'], ['A#2', 'F3', 'D4'], ['A2', 'E3', 'C#4']))]; tune(bassoon, [('D3', 0, .5), ('E3', .5, .5), ('F3', 1, .8), ('E3', 2, .5), ('C#3', 2.5, .5), ('D3', 3, .8), ('F3', 4, .8), ('E3', 5, .8)], 32.78, 0.30, q, -0.2); [put(tabor(.09 * (1.3 if j % 2 == 0 else .7), j % 4 == 3, j), 32.78 + q / 2 * j, 1.0, .25) for j in range(12)]
# 18. a pinch of salt
tanp(34.27, 37.1, 0.13, 0.55); sit([('A4', 0, 1), ('F#4', 1, 1), ('D4', 2, 2)], 34.40, 0.24, 0.2, 0.1, 1.0); cel([('D6', 0, .8), ('F#6', .5, .6), ('A6', 1, .6), ('D7', 1.5, .5)], 34.84, 0.12, 0.2, 0.2)
# 19. supper
harmo(['D3', 'A3', 'D4', 'F#4'], 35.42, 0.80, 0.17); harmo(['G2', 'D3', 'B3', 'D4'], 36.24, 0.42, 0.17); harmo(['D3', 'A3', 'F#4'], 36.68, 0.42, 0.16); ban(TW, 35.44, 0.375, 0.34); tb(35.42, 37.1, 0.1375, 'D..n..t.D..n.nt.', 0.15); st(['D3', 'A3'], 35.42, 1.6, 0.12, 0.3, 0.2, 1400)
# 20. the bill
[put(woodblock(.10, 1100 if j % 2 else 850), 37.22 + .215 * j, 1.0, .35) for j in range(8)]; tune(bassoon, TD, 37.24, 0.28, 0.345, -0.2, .5); sq(['D2', 'A2', 'F3'], 37.20, .55, .22, .08, .08, 1300); sq(['A#1', 'F2', 'D3'], 37.77, .55, .22, .08, .08, 1300); sq(['A1', 'E2', 'C#3', 'G3'], 38.34, .60, .24, .08, .04, 1500); [put(pizz(hz(q), vel=.22), 37.47 + .19 * j, 1.0, .4) for j, q in enumerate(['A5', 'G5', 'F5', 'E5', 'D5', 'A#4', 'A4'])]
# 21. the storm pulls it to pieces
put(tremolo(['D4', 'D#4', 'A4'], 1.65, 0.24, 14, 3000, .2, .05), 38.96); put(troll(hz('D2') * 2, 1.6, .25, .7, 17), 38.98); ost(38.98, 40.6, ['D2', 'C#2', 'C2', 'B1', 'A#1', 'A1'], 0.09, .34, .5, (0, 1, 12, 6), 2100); put(brass(['D2', 'A2', 'D#3', 'A3', 'C#4'], .45, .62, .02, .12, 2600), 39.42); put(cymbal(.22, 1.4), 39.42); [put(brass([hz(a), hz(b)], .13, .40, .01, .05, 2400), 39.62 + .17 * j, 1.0, .3 - .12 * j) for j, (a, b) in enumerate((('F#4', 'D#4'), ('E4', 'C#4'), ('D#4', 'C4'), ('C#4', 'A#3'), ('C4', 'A3'), ('A3', 'F#3')))]; [put(timp(hz('D2') * 2 ** ((12 - 2 * j) / 12), .34), 39.62 + .17 * j) for j in range(6)]
# 22. the gate is open
put(boom(1.6, .32, 50, 34), 40.72); tanp(40.95, 45.2, 0.12, 0.55); sq(['D2', 'A2', 'F#3', 'A3', 'D4'], 40.92, .95, .30, .35, .15, 1900); sq(['C3', 'G3', 'E4'], 41.90, .42, .28, .1, .1, 1900); sq(['G2', 'D3', 'B3', 'D4'], 42.34, .75, .30, .1, .25, 1900); ban(TW, 41.02, 0.415, 0.40); tune(horn, oc(TW, -1), 41.02, 0.30, 0.415, -0.2); tb(41.02, 42.85, 0.138, 'D.nnt.nnD.nnt.nn', 0.20); hrp(['D3', 'A3', 'D4', 'F#4', 'A4', 'D5', 'F#5'], 41.00, 0.05, 0.18, 1.6)
# 23. a low bank in a field: the flute has the last word
st(['D3', 'A3', 'F#4'], 43.02, 2.0, 0.12, 0.5, 0.5, 1500); ban(AW, 43.06, 0.37, 0.32); hrp(['D3', 'A3', 'D4', 'F#4', 'A4', 'D5'], 44.02, 0.06, 0.15, 1.6); cel([('A5', 0, .7), ('D6', 1, .8)], 44.55, 0.13, 0.18, 0.2); [put(sitar(hz(q), 1.4, .20), 44.92 + .04 * j, 1.0, -.2 + .1 * j) for j, q in enumerate(['D2', 'A2', 'D3', 'A3', 'D4'])]
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.0), (39.0, 1.0), (39.35, 0.62), (40.45, 0.52), (40.72, 1.0), (43.0, 1.0), (43.6, 0.9), (45.15, 0.9), (45.5, 0.0), (45.6, 0.0)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
OUT = [(-0.3, 8.55, 1), (10.8, 13.0, 1), (15.3, 21.9, 1), (24.95, 34.2, 1), (38.95, 45.35, 1)]; bed(air(70, 650), OUT, 0.0056, -0.35); bed(air(90, 1400), OUT, 0.0038, 0.35)   # open air
INS = [(8.55, 10.8, 1), (13.0, 15.3, 1), (21.9, 24.95, 1), (34.2, 38.95, 1)]; bed(air(60, 420), INS, 0.0050, 0.1); bed(room(DUR, 34)[:N], INS, 0.0034, -0.2)
amb = reverb(amb, 2.0, 0.2, seed=9)

# ================= MIX =================
voice = load('narration.mp3')[:N]; voice = np.pad(voice, (0, N - len(voice)))
hop = 441; fr = N // hop; rms = np.sqrt((voice[:fr * hop].reshape(fr, hop) ** 2).mean(1))
act = np.clip((20 * np.log10(rms + 1e-6) + 42) / 14, 0, 1); env = np.zeros(fr); y = 0
for i, a in enumerate(act): y += (0.5 if a > y else 0.035) * (a - y); env[i] = y
duckv = np.interp(np.arange(N), np.arange(fr) * hop, env)
def level(x):
    m = x if x.ndim == 1 else x.mean(0); a = np.abs(m); return 20 * np.log10(np.sqrt((m[a > 1e-4] ** 2).mean()) + 1e-9)
v_db = level(voice); m_db = level(music)
music_g = 10 ** ((v_db - 9.6 - m_db) / 20)
fx.y *= 2.5; amb *= 4.2
mix = np.stack([voice, voice]) * 0.95 + music * music_g * (1 - 0.38 * duckv) + fx.y * (1 - 0.42 * duckv) + amb * (1 - 0.25 * duckv)
fo = int(1.0 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')


# ================= THE CULLINAN DIAMOND, 1905: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, a small caper in G minor for plucked strings, clarinet, bassoon, marimba, celesta and horns. One tiptoeing
# tune runs through it. It creeps in at the post office counter, puffs itself up into a mock-grand march for the decoy ship, goes back on
# tiptoe while the real stone is wrapped, and turns to G major once the trick has worked. The nine stones are nine rising notes.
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
def shimmer(d=0.9, vel=1.0, seed=1, f=2400):   # light running over a facet: a few glassy partials, very soft
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n)
    for k in range(7): i = int(r.uniform(0, .45) * d * SR); t = tt(n - i); x[i:] += r.uniform(.4, 1) * np.sin(2 * np.pi * f * r.choice([1, 1.189, 1.498, 2, 2.378, 2.997]) * t) * np.exp(-t * r.uniform(5, 9)) * np.minimum(1, t / .004)
    return vel * norm(x)
def brassy(vel=1.0, seed=1, f=1500):   # a small brass weight set down on a brass pan
    r = np.random.default_rng(seed); n = int(0.6 * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * m * r.uniform(.99, 1.01) * t) * np.exp(-t * q) for m, a, q in ((1, 1, 9), (1.72, .7, 13), (2.61, .5, 18), (3.9, .3, 26))) + .7 * filt(r.standard_normal(n), 900, 6000) * np.exp(-t * 120))
def pickx(vel=1.0, seed=1):   # an iron pick on hard blue ground
    r = np.random.default_rng(seed); n = int(0.32 * SR); t = tt(n); return vel * norm(.7 * np.sin(2 * np.pi * 2650 * r.uniform(.93, 1.07) * t) * np.exp(-t * 26) + filt(r.standard_normal(n), 500, 5000) * np.exp(-t * 70) + .6 * np.sin(2 * np.pi * 130 * t) * np.exp(-t * 34))
def ratchet(d, r0, r1, vel=1.0, seed=2):   # the safe's wheel: heavy clicks that slow down
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n + 900); at = 0.0
    while at < d: i = int(at * SR); m = 800; x[i:i + m] += r.uniform(.7, 1) * norm(filt(r.standard_normal(m), 500, 3600) * np.exp(-tt(m) * 260) + .5 * np.sin(2 * np.pi * 420 * tt(m)) * np.exp(-tt(m) * 160)); at += 1 / (r0 + (r1 - r0) * at / d)
    return vel * norm(x[:n])
def bolt(vel=1.0, seed=3): r = np.random.default_rng(seed); n = int(0.6 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 88 * t) * np.exp(-t * 13) + .6 * np.sin(2 * np.pi * 236 * t) * np.exp(-t * 17) + .4 * np.sin(2 * np.pi * 611 * t) * np.exp(-t * 15) + .7 * filt(r.standard_normal(n), 300, 3800) * np.exp(-t * 60))
def powder(vel=1.0, seed=4): r = np.random.default_rng(seed); n = int(0.7 * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 120, 5200) * np.exp(-t * 11) * np.minimum(1, t / .008) + .7 * np.sin(2 * np.pi * np.cumsum(70 + 60 * np.exp(-t * 20)) / SR) * np.exp(-t * 10))   # flash powder going off
def twine(d, vel=1.0, seed=5): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 900, 5200) * (.5 + .5 * np.abs(np.sin(2 * np.pi * (26 + 30 * t / d) * t)))) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .7   # string dragged over a cardboard edge
def cleave(vel=1.0, seed=6): r = np.random.default_rng(seed); n = int(1.6 * SR); t = tt(n); return vel * norm(1.2 * filt(r.standard_normal(n), 1200, 11000) * np.exp(-t * 95) + .8 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 32) + sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * q) for f, a, q in ((3120, .32, 5), (4410, .24, 6.5), (5870, .16, 8), (2210, .2, 7))))   # one clean tap, and the stone rings
def lathe_(d, vel=1.0, seed=8): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 1500, 4200) * (.8 + .2 * np.sin(2 * np.pi * 19 * t)) + .35 * np.sin(2 * np.pi * 218 * t) + .2 * np.sin(2 * np.pi * 437 * t))   # polishing wheels under a belt drive
gasp = lambda vel=1.0, seed=9: shaped(crowd(0.7, 1.0, seed), [(0, 0), (.12, 1), (.7, 0)]) * vel
# 1. the counter: the stone goes into the box
fx.add(shimmer(1.2, 1.0, 1), 0.06, 0.018, -0.1); fx.add(silk(0.5, 1.0, 61), 0.85, 0.020); fx.add(low(thud(1.0, 21, 160), 900), 1.74, 0.040); fx.add(rustle(0.35, 1.0, 60, 1500, 7000, 62), 1.66, 0.026); fx.add(shimmer(0.8, 1.0, 2, 2100), 1.6, 0.012, 0.2); fx.add(fade(murmur(4.4, 1.0, 5, 6), 0.2, 0.2), 0.0, 0.009, -0.3)
# 2. pushed across, and stamped
fx.add(shaped(scrape(0.6, 1.0, 14), [(0, 0), (.1, 1), (.6, .1)]), 2.56, 0.030, 0.1); fx.add(silk(0.35, 1.0, 63), 3.1, 0.018, -0.3); fx.add(shaped(whoosh(0.3, 1.0), [(0, .1), (.22, 1), (.3, 0)]), 3.72, 0.022); fx.add(stampx(1.0), 3.97, 0.150); fx.add(low(thud(1.0, 24, 90), 500), 3.97, 0.080); fx.add(paper(1.0, 0.2), 4.22, 0.018, 0.2)
# 3. the open pit
fx.add(W0(2.65, 21, 430), 4.58, 0.034, -0.2); [fx.add(pickx(1.0, 30 + j), a, g, p) for j, (a, g, p) in enumerate(((4.78, .020, -.5), (5.02, .012, .5), (5.42, .022, -.3), (5.77, .013, .6), (6.08, .019, -.6), (6.41, .012, .3), (6.75, .020, -.2), (7.02, .012, .5)))]; fx.add(fade(wheels(2.6, 1.0, 84), 0.2, 0.2), 4.6, 0.017, 0.4); steps1([4.75 + 0.36 * j for j in range(7)], 0.026, -0.1, 7); fx.add(low(rattle(0.9, 1.0, 4), 1500), 5.5, 0.018, 0.6); fx.add(steamhorn(0.7, 1.0, 330), 4.66, 0.005, 0.6)
# 4. the flash; worked loose
fx.add(shimmer(1.1, 1.0, 3, 2700), 7.42, 0.036); fx.add(silk(0.4, 1.0, 64), 7.4, 0.022, -0.2); fx.add(shaped(scrape(0.4, 1.0, 15), [(0, 0), (.15, 1), (.4, 0)]), 7.93, 0.040, 0.1); [fx.add(tap(1.0), 8.08 + 0.09 * j, 0.026 - .004 * j, 0.2 * (-1) ** j) for j in range(5)]; fx.add(gasp(1.0, 9), 8.42, 0.017, 0.3); fx.add(shimmer(0.7, 1.0, 4, 2300), 8.5, 0.014)
# 5. a pin in the map
fx.add(paper(1.0, 0.3), 8.96, 0.026, -0.2); fx.add(shaped(whoosh(0.55, 1.0), [(0, .1), (.45, 1), (.55, 0)]), 9.02, 0.020); fx.add(tap(1.0), 9.52, 0.050); fx.add(thud(1.0, 23, 210), 9.52, 0.056)
# 6. on the scales
fx.add(creak(0.4, 1.0, 620, 31), 10.95, 0.008, -0.2); [fx.add(brassy(1.0, 40 + j, f), a, g, 0.35) for j, (a, f, g) in enumerate(((11.35, 980, .040), (11.75, 1240, .036), (12.15, 1560, .034)))]; [fx.add(brassy(1.0, 50 + j, 2100), 12.5 + 0.3 * j, 0.008 - .0018 * j, 0.1) for j in range(4)]; fx.add(fade(murmur(3.3, 1.0, 7, 5), 0.2, 0.2), 10.8, 0.007, -0.4); [fx.add(click(1.0, 0.012, 900, 5200), 10.85 + 0.5 * j, 0.007, 0.5) for j in range(6)]
# 7. the bank: nine thousand visitors
fx.add(shaped(crowd(3.7, 1.0, 21), [(0, .15), (1.6, .3), (3.0, 1), (3.7, .8)]), 14.12, 0.020, 0.2); fx.add(shimmer(0.5, 1.0, 5, 3200), 14.28, 0.010, -0.4); fx.add(shimmer(0.6, 1.0, 6, 2600), 14.75, 0.013, -0.1); fx.add(shimmer(1.0, 1.0, 7, 2000), 15.2, 0.019, 0.3); fx.add(shaped(whoosh(1.3, 1.0), [(0, .1), (.7, 1), (1.3, 0)]), 15.8, 0.016); fx.add(gasp(1.0, 22), 16.5, 0.012, -0.3)
# 8. the evening papers
[fx.add(paper(1.0, 0.32), a, g, p) for a, g, p in ((17.86, .032, 0), (18.02, .034, -.4), (18.22, .040, 0), (18.42, .034, .4))]; fx.add(fade(murmur(1.5, 1.0, 9, 6), 0.1, 0.15), 17.86, 0.010, 0.4); steps1([17.95, 18.34, 18.74, 19.12], 0.014, 0.5, 13)
# 9. six thousand miles
fx.add(paper(1.0, 0.25), 19.36, 0.020, 0.2); fx.add(fade(low(waves(1.6, 1.0, 1.2, 9, 1200), 1200), 0.15, 0.2), 19.4, 0.024); [fx.add(tap(1.0), 19.44 + 0.115 * j, 0.012, -0.3 + .05 * j) for j in range(13)]
# 10. behind closed doors: a clock, a chair
[fx.add(tap(1.0) if j % 2 else click(1.0, 0.014, 900, 5200), 21.1 + 0.5 * j, 0.014, 0.5) for j in range(4)]; fx.add(creak(0.4, 1.0, 190, 33), 21.2, 0.018, -0.4); fx.add(silk(0.4, 1.0, 65), 21.4, 0.014, -0.3); fx.add(silk(0.35, 1.0, 66), 22.05, 0.014, 0.3)
# 11. the stand-in is locked up
fx.add(low(thud(1.0, 26, 150), 900), 23.58, 0.038); fx.add(creak(0.3, 1.0, 330, 34), 23.74, 0.014); fx.add(slam(1.0, 7), 24.03, 0.050); fx.add(brassy(1.0, 61, 1800), 24.26, 0.012); fx.add(ratchet(0.16, 30, 26, 1.0, 9), 24.31, 0.034); fx.add(bolt(1.0, 12), 24.46, 0.042)
# 12. up the gangway with as much fuss as possible
fx.add(steamhorn(1.35, 1.0, 118), 24.62, 0.026, 0.4); fx.add(shaped(crowd(1.6, 1.0, 23), [(0, .5), (.6, 1), (1.6, .8)]), 24.6, 0.020, -0.3); steps1([24.66 + 0.31 * j for j in range(5)], 0.030, 0.0, 17); steps1([24.75 + 0.31 * j for j in range(5)], 0.024, -0.2, 27); fx.add(powder(1.0), 25.12, 0.062, -0.1); [fx.add(gull(1.0, 0.42), a, 0.010, q) for a, q in ((24.95, .5), (25.6, -.5))]; fx.add(jingle(1.0, 4), 25.3, 0.012, 0.1)
# 13. at sea
fx.add(fade(waves(2.3, 1.0, 1.5, 15, 2400), 0.1, 0.2), 26.1, 0.056); fx.add(fade(low(rumble(2.2, 1.0, 14, 120), 240), 0.1, 0.2), 26.15, 0.036); [fx.add(gull(1.0, 0.42), a, 0.010, q) for a, q in ((26.5, -.5), (27.3, .5))]; fx.add(shaped(hiss(2.0, 1.0), [(0, .4), (1.0, 1), (2.0, .4)]), 26.2, 0.010, 0.2)
# 14. the captain's safe
fx.add(ratchet(0.92, 17, 8, 1.0, 10), 28.4, 0.042, 0.05); fx.add(bolt(1.0, 13), 29.34, 0.072); [fx.add(creak(0.5, 1.0, 130 + 20 * j, 40 + j), 28.5 + 0.75 * j, 0.018, 0.5 * (-1) ** j) for j in range(2)]; fx.add(fade(low(waves(1.8, 1.0, 1.4, 16, 500), 420), 0.1, 0.15), 28.3, 0.034); fx.add(silk(0.4, 1.0, 67), 29.3, 0.016, 0.2)
# 15-16. a plain box, a length of string
fx.add(shimmer(0.7, 1.0, 8, 2200), 30.2, 0.012); fx.add(low(thud(1.0, 27, 150), 900), 30.84, 0.030); fx.add(rustle(0.3, 1.0, 60, 1500, 7000, 68), 30.74, 0.024); fx.add(silk(0.25, 1.0, 69), 31.1, 0.014); fx.add(thud(1.0, 28, 240), 31.6, 0.040); fx.add(paper(1.0, 0.25), 31.9, 0.024); fx.add(twine(0.40, 1.0, 5), 32.0, 0.024, -0.2); fx.add(twine(0.34, 1.0, 6), 32.42, 0.024, 0.2); fx.add(twine(0.2, 1.0, 7), 32.78, 0.026); [fx.add(tap(1.0), 32.98 + 0.09 * j, 0.034, 0.1 + .1 * j) for j in range(3)]; fx.add(paper(1.0, 0.2), 33.22, 0.024, -0.2)
# 17. one parcel among hundreds
fx.add(fade(murmur(1.8, 1.0, 11, 7), 0.15, 0.2), 33.55, 0.010, 0.3); [fx.add(low(thud(1.0, 60 + j, 170), 1300), a, 0.017, q) for j, (a, q) in enumerate(((33.8, .5), (34.15, -.6), (34.45, .6), (35.15, -.4)))]; fx.add(shaped(whoosh(0.42, 1.0), [(0, .1), (.2, 1), (.42, .1)]), 34.54, 0.024); fx.add(thud(1.0, 29, 150), 34.95, 0.066, 0.2); fx.add(paper(1.0, 0.2), 34.96, 0.028, 0.2); fx.add(creak(0.25, 1.0, 420, 43), 35.0, 0.014, 0.3)
# 18. it worked
fx.add(gasp(1.0, 31), 35.46, 0.022); fx.add(shimmer(1.0, 1.0, 9, 2350), 35.5, 0.024); fx.add(shaped(claps(0.75, 1.0, 6, 30), [(0, .2), (.3, 1), (.75, .4)]), 35.72, 0.010, 0.3)
# 19. the council votes
fx.add(shaped(crowd(2.8, 0.9, 33), [(0, .4), (.7, 1), (1.6, .5), (2.8, .6)]), 36.47, 0.013, 0.2); fx.add(silk(0.6, 1.0, 71), 36.75, 0.020, 0.3); fx.add(silk(0.5, 1.0, 72), 37.05, 0.016, -0.2); fx.add(pen(0.9, 1.0, 5), 37.9, 0.014, -0.4); fx.add(gavel(1.0, 2), 39.02, 0.052, -0.3)
# 20. Sandringham
fx.add(shaped(claps(1.5, 1.0, 7, 60), [(0, 0), (.4, 1), (1.5, .5)]), 40.1, 0.010, 0.1); fx.add(fade(crackle(2.2, 1.0, 9, 38), 0.2, 0.2), 39.35, 0.006, 0.0); fx.add(silk(0.5, 1.0, 73), 39.5, 0.018, -0.2); fx.add(shimmer(0.8, 1.0, 10, 2300), 39.8, 0.013)
# 21. one blow
fx.add(fade(lathe_(1.4, 1.0, 8), 0.1, 0.15), 41.6, 0.007, 0.4); fx.add(shaped(whoosh(0.2, 1.0), [(0, .1), (.17, 1), (.2, 0)]), 42.02, 0.020); fx.add(cleave(1.0), 42.2, 0.105); fx.add(low(thud(1.0, 30, 100), 600), 42.2, 0.050); fx.add(gasp(1.0, 34), 42.32, 0.016, 0.3)
# 22-23. nine stones; the largest
[fx.add(shimmer(0.5, 1.0, 80 + j, 1900 * 2 ** (j / 12)), 42.98 + 0.075 * j, 0.009, -0.4 + .1 * j) for j in range(9)]; fx.add(shaped(whoosh(0.8, 1.0), [(0, .1), (.35, 1), (.8, 0)]), 44.1, 0.022); fx.add(shimmer(1.4, 1.0, 11, 2100), 44.55, 0.030)
# 24. the Tower, today
fx.add(fade(murmur(4.4, 1.0, 13, 6), 0.4, 0.8), 45.95, 0.011, 0.3); steps1([46.1 + 0.55 * j for j in range(6)], 0.010, 0.5, 33); fx.add(silk(0.4, 1.0, 74), 47.75, 0.014); fx.add(shimmer(1.2, 1.0, 12, 2400), 48.3, 0.012, 0.1); fx.add(stampx(1.0), 49.62, 0.040)
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.0), (50.2, 1.0), (50.42, 0.0), (50.6, 0.0)]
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
# ---- the tune, five beats: up from the fifth, a hop, a slip back below
TA = [('D4', 0, .5), ('G4', .5, .5), ('A#4', 1, .5), ('A4', 1.5, 1), ('D4', 2.5, .5), ('F#4', 3, .5), ('G4', 3.5, 1.5)]
TB = [('D4', 0, .5), ('G4', .5, .5), ('C5', 1, .5), ('A#4', 1.5, 1), ('A4', 2.5, .5), ('F#4', 3, .5), ('D4', 3.5, 1.5)]
TM = [('D4', 0, .5), ('G4', .5, .5), ('B4', 1, .5), ('A4', 1.5, 1), ('D4', 2.5, .5), ('F#4', 3, .5), ('G4', 3.5, 1.5)]
TN = [('E4', 0, .5), ('A4', .5, .5), ('C5', 1, .5), ('B4', 1.5, 1), ('G4', 2.5, .5), ('A4', 3, .5), ('D5', 3.5, 1.5)]
F4 = 2 ** (5 / 12); EB = 2 ** (-4 / 12); LO = 0.5
# 1. the counter, on tiptoe
q = 0.49; creep(0.03, 5, q, ['G2', 'G2', 'D#2'], 0.36, 0.09); tune(clar, TA, 0.03, 0.30, q, 0.12); cel([('D6', 0, .8), ('G6', 1, .9), ('A#6', 2, .7)], 1.52, 0.15, 0.12); st(['G3', 'A#3', 'D4'], 0.03, 2.3, 0.10, 0.3, 0.2, 1200)
# 2. across the counter; a stop for the stamp; a wink
creep(2.58, 3, 0.46, ['C3', 'D3'], 0.34, 0.08); tune(clar, cut(TB, 0, 2.6), 2.58, 0.28, 0.46, 0.12); put(swell_cym(0.55, 0.10), 3.42); stab(['G2', 'D3', 'A#3', 'G4'], 3.97, 0.42); put(timp(hz('G2'), 0.42), 3.97); put(bsn(hz('D3'), .14, .26), 4.26, 1.0, -0.2); put(bsn(hz('G2'), .22, .28), 4.42, 1.0, -0.2)
# 3. the big hole: open strings, a horn, work going on underneath
sq(['G2', 'D3', 'A#3', 'D4'], 4.62, 1.3, 0.26, 0.10, 0.25, 1900); sq(['D#2', 'A#2', 'G3', 'D#4'], 5.92, 1.3, 0.28, 0.12, 0.2, 2000); tune(horn, [('D4', 0, 1), ('G4', 1, 1), ('A#4', 2, 1), ('A4', 3, 2), ('G4', 5, 1), ('D#4', 6, 2)], 4.64, 0.34, 0.31, -0.15); [put(mar(hz(['G3', 'D4', 'A#3', 'D4', 'G3', 'D4', 'A#3', 'D4', 'D#3', 'A#3', 'G3', 'A#3', 'D#3', 'A#3', 'G3', 'A#3'][j]), 0.20 * (1.2 if j % 4 == 0 else .8)), 4.62 + 0.1625 * j, 1.0, 0.25 * (-1) ** j) for j in range(16)]; [put(timp(hz('G2'), 0.26), 4.62 + 0.65 * j) for j in range(4)]
# 4. the flash
put(tremolo(['A4', 'D5', 'D#5'], 1.2, 0.13, 13, 4200, 0.25, 0.12), 7.2); hrp(['D5', 'F5', 'A5', 'D6', 'F6', 'A6'], 7.40, 0.045, 0.20, 1.4); cel([('D6', 0, 1), ('A6', 1, .9), ('D7', 2, .8)], 7.5, 0.20, 0.13); put(swell_cym(0.9, 0.16), 7.45); put(brass(['A#2', 'F3', 'D4', 'F4', 'A#4'], 0.62, 0.42, 0.05, 0.15, 2300), 8.32); sq(['A#2', 'F3', 'D4', 'A#4'], 8.30, 0.62, 0.34, 0.05, 0.12, 2200); put(timp(hz('A#2'), 0.42), 8.32)
# 5. where in the world
pz([('G3', 0, .8), ('A#3', 1, .8), ('D4', 2, .9), ('G4', 3, 1)], 8.98, 0.32, 0.135); stab(['C3', 'G3', 'D#4'], 9.52, 0.40); put(timp(hz('C3'), 0.34), 9.52); tune(clar, cut(TA, 0, 2.6), 9.62, 0.26, 0.40, 0.1, F4 / 2 * 1.0); sq(['C3', 'G3', 'D#4'], 9.55, 0.6, 0.16, 0.08, 0.15, 1600); sq(['D3', 'A3', 'F#4'], 10.16, 0.56, 0.18, 0.08, 0.06, 1700)
# 6. the scales: low, high, low, high, until they balance
s = 0.31; [put(pizz(hz(a), vel=0.32), 10.78 + s * j, 1.0, -0.35 if j % 2 == 0 else 0.35) for j, a in enumerate(['G2', 'D4', 'G2', 'D#4', 'A2', 'E4', 'A2', 'F4', 'A#2', 'F#4'])]; tune(bsn, [(a, b, d) for a, b, d in TA], 10.78, 0.26, 0.31, -0.2, LO); tune(clar, TB, 12.33, 0.26, 0.24, 0.2, 1.0); [put(woodblock(0.08, 1000), 10.78 + s * (j + .5), 1.0, 0.3) for j in range(9)]; sq(['D3', 'A3', 'C4', 'F#4'], 12.5, 0.95, 0.20, 0.7, 0.05, 1900); put(brass(['G2', 'D3', 'B3', 'G4'], 0.55, 0.38, 0.03, 0.15, 2300), 13.48); put(timp(hz('G2'), 0.40), 13.48); put(glock(hz('G6'), 1.2, 0.10), 13.48)
# 7. side by side: three sizes, three notes; then the whole hall
cel([('D6', 0, .7)], 14.28, 0.16); cel([('G5', 0, .9)], 14.76, 0.20); cel([('G4', 0, 1), ('B4', 0, .8), ('D5', 0, .8)], 15.18, 0.26); creep(14.14, 4, 0.40, ['G2', 'E2'], 0.30, 0.06); put(swell_cym(1.0, 0.18), 15.45); W = 0.285
tune(vln, TM, 15.76, 0.34, 0.40, 0.12); tune(horn, TM, 15.76, 0.30, 0.40, -0.2, LO); sq(['G2', 'D3', 'B3', 'D4'], 15.74, 0.8, 0.26, 0.10, 0.2, 2000); sq(['C3', 'G3', 'E4'], 16.54, 0.6, 0.26, 0.08, 0.15, 2000); sq(['D3', 'A3', 'F#4'], 17.12, 0.24, 0.26, 0.05, 0.1, 2000); sq(['G2', 'D3', 'B3', 'G4'], 17.36, 0.40, 0.32, 0.04, 0.08, 2200); hrp(['G3', 'B3', 'D4', 'G4', 'B4', 'D5'], 15.78, 0.05, 0.17); [put(timp(hz('G2'), g), a) for a, g in ((15.76, .32), (16.56, .24), (17.36, .40))]
# 8. but
put(bsn(hz('G2'), .5, .30), 17.88, 1.0, -0.2); put(bsn(hz('F#2'), .5, .28), 18.40, 1.0, -0.2); put(tremolo(['A#3', 'D4', 'C#4'], 1.4, 0.13, 12, 1900, 0.3, 0.1), 17.9); pz([('D4', 0, .8), ('C#4', 1, .7), ('D4', 2, .8), ('C#4', 3, .7), ('D4', 4, .9)], 18.2, 0.26, 0.21, 0.2)
# 9. six thousand miles of it
[put(mar(hz(a), 0.24), 19.42 + 0.125 * j, 1.0, 0.3 * (-1) ** j) for j, a in enumerate(['G3', 'D4', 'A#3', 'D4', 'G#3', 'D4', 'B3', 'D4', 'A3', 'D#4', 'C4', 'D#4'])]; sq(['G2', 'D3'], 19.38, 0.5, 0.22, 0.05, 0.1, 1300); sq(['G#2', 'D3'], 19.90, 0.5, 0.24, 0.05, 0.1, 1400); put(brass(['F#2', 'C3', 'D#3', 'A3'], 0.45, 0.40, 0.03, 0.12, 1900), 20.40); put(timp(hz('F#2'), 0.36), 20.40)
# 10-11. a clever trick: the tune with its collar up
q = 0.43; creep(21.10, 8, q, ['G2', 'G2', 'C3', 'D3'], 0.38, 0.12); tune(clar, TA, 21.10, 0.32, q, 0.15); [put(brushes(0.05), 21.10 + q * (j + .5), 1.0, -0.3) for j in range(7)]; tune(bsn, TB, 23.16, 0.28, 0.285, -0.2, LO); [put(pizz(hz(a), vel=0.30), 23.16 + 0.285 * j, 1.0, -0.1) for j, a in enumerate(['C3', 'G3', 'A2', 'D3'])]; stab(['D3', 'A3', 'C4', 'F#4'], 24.04, 0.36); put(pizz(hz('D3'), vel=.30), 24.32); put(pizz(hz('D2'), vel=.36), 24.46)
# 12. the decoy: a march far too grand for the job
M = 0.258; ch = [['G2', 'D3', 'B3', 'G4'], ['D3', 'A3', 'F#4'], ['E3', 'B3', 'G4'], ['D3', 'A3', 'F#4', 'D5'], ['G2', 'D3', 'B3', 'G4'], ['D3', 'C4', 'F#4', 'A4']]
[put(brass(c, 0.17, 0.42 if j % 2 == 0 else 0.32, 0.02, 0.06, 2600), 24.62 + M * j) for j, c in enumerate(ch)]; [put(tabor(0.15 * (1.3 if j % 2 == 0 else .7), j % 4 == 3, j), 24.62 + M / 2 * j, 1.0, 0.25) for j in range(12)]; tune(horn, [('D4', 0, 1), ('G4', 1, .5), ('A4', 1.5, .5), ('B4', 2, 1), ('A4', 3, .5), ('G4', 3.5, .5), ('D5', 4, 2)], 24.62, 0.44, M, -0.1); tune(wh, [('D5', 0, 1), ('G5', 1, .5), ('A5', 1.5, .5), ('B5', 2, 1), ('A5', 3, .5), ('G5', 3.5, .5), ('D6', 4, 2)], 24.62, 0.13, M, 0.3); [put(bdrum(0.42), 24.62 + 2 * M * j) for j in range(3)]; put(cymbal(0.13, 1.6), 24.62)
# 13. and a fine wide sea for everybody to believe in
sq(['C2', 'G2', 'E3', 'C4'], 26.17, 1.05, 0.36, 0.08, 0.25, 2200); sq(['G2', 'D3', 'B3', 'G4'], 27.22, 1.0, 0.36, 0.10, 0.2, 2200); tune(vln, [('G4', 0, 1), ('C5', 1, 1), ('E5', 2, 1.5), ('D5', 3.5, .5), ('G4', 4, 1), ('B4', 5, 1), ('D5', 6, 1.6)], 26.18, 0.42, 0.265, 0.15); tune(horn, [('E4', 0, 2), ('G4', 2, 2), ('D4', 4, 2), ('G4', 6, 1.6)], 26.18, 0.32, 0.265, -0.2); arp([['C3', 'G3', 'C4', 'E4'], ['C3', 'G3', 'C4', 'E4'], ['G2', 'D3', 'G3', 'B3'], ['G2', 'D3', 'G3', 'B3']], 26.18, 0.1325, 0.20, harp, 0.35); put(timp(hz('C3'), 0.38), 26.17); put(timp(hz('G2'), 0.34), 27.22); put(cymbal(0.10, 1.8), 26.17)
# 14. heavy protection
[put(field(0.26), 28.34 + 0.24 * j) for j in range(4)]; ost(28.34, 29.30, ['G2', 'D#2'], 0.12, 0.26, 0.3, (0, 0, 12, 0), 1500); put(brass(['D2', 'A2', 'D3', 'F#3'], 0.42, 0.44, 0.02, 0.15, 2000), 29.34); put(timp(hz('D2') * 2, 0.5), 29.34); put(bsn(hz('F#3'), .12, .22), 29.78, 1.0, -0.2); put(bsn(hz('D3'), .14, .22), 29.92, 1.0, -0.2)
# 15-16. meanwhile: hardly anything at all
q = 0.45; creep(30.14, 8, q, ['G2', 'G2', 'D#2', 'D2'], 0.30, 0.07); cel([(a[:-1] + str(int(a[-1]) + 1), b, .8) for a, b, d in TA], 30.14, 0.24, q, 0.15); tune(clar, TB, 32.32, 0.22, 0.24, -0.1); st(['G3', 'D4'], 30.14, 1.7, 0.09, 0.4, 0.2, 1200); [put(pizz(hz(a), vel=0.24), 32.98 + 0.09 * j, 1.0, 0.2) for j, a in enumerate(['A4', 'C5', 'D5'])]
# 17. off it goes with all the others
r = 0.115; ln = ['G3', 'D4', 'A#3', 'D4', 'G3', 'D4', 'A#3', 'D4', 'D3', 'C4', 'F#3', 'C4', 'D3', 'C4', 'F#3', 'D4']; [put(mar(hz(a), 0.26 * (1.2 if j % 4 == 0 else .75)), 33.57 + r * j, 1.0, 0.3 * (-1) ** j) for j, a in enumerate(ln[:12])]; [put(pizz(hz(a), vel=0.32), 33.57 + 2 * r * j, 1.0, -0.15) for j, a in enumerate(['G2', 'D3', 'G2', 'D3', 'D2', 'A2'])]; tune(wh, TA, 33.57, 0.13, 0.27, 0.25, 2.0); hrp(['D4', 'F#4', 'A4', 'C5', 'D5', 'F#5', 'A5'], 34.58, 0.05, 0.18, 1.0); stab(['D2', 'D3', 'F#3'], 34.95, 0.44); put(woodblock(0.14, 700), 34.95)
# 18. and it worked
put(swell_cym(0.35, 0.16), 35.42); put(pizz(hz('D4'), vel=.3), 35.44); put(pizz(hz('F#4'), vel=.3), 35.58); put(brass(['G2', 'D3', 'G3', 'B3', 'D4', 'G4'], 0.55, 0.60, 0.02, 0.2, 2900), 35.74); put(cymbal(0.20, 1.6), 35.74); put(timp(hz('G2'), 0.55), 35.74); hrp(['G4', 'B4', 'D5', 'G5', 'B5', 'D6'], 35.76, 0.04, 0.20, 1.2); sq(['G2', 'D3', 'B3', 'G4', 'D5'], 35.74, 0.62, 0.36, 0.03, 0.12, 2600)
# 19. a government counts its money
A = 0.355; sq(['D#2', 'A#2', 'G3', 'D#4'], 36.48, 1.4, 0.24, 0.12, 0.2, 1800); sq(['F2', 'C3', 'A3', 'F4'], 37.90, 1.3, 0.27, 0.12, 0.1, 1900); tune(horn, [('A#3', 0, 1), ('D#4', 1, 1), ('G4', 2, 1.5), ('F4', 3.5, .5), ('C4', 4, 1), ('F4', 5, 1), ('A4', 6, 1.6)], 36.50, 0.34, A, -0.15); [put(pizz(hz(a), vel=0.30), 36.50 + A * j, 1.0, 0.1) for j, a in enumerate(['D#3', 'A#3', 'D#3', 'A#3', 'F3', 'C4', 'F3'])]; [put(tabor(0.09, j % 2 == 1, j), 36.50 + A / 2 * j, 1.0, 0.25) for j in range(15)]; put(swell_cym(0.7, 0.16), 38.6)
# 20. for the king
K = 0.30; fan = [('F4', 0, .5), ('A#4', .5, .5), ('D5', 1, .5), ('C5', 1.5, 1), ('F4', 2.5, .5), ('A4', 3, .5), ('A#4', 3.5, 1.2), ('D5', 4.7, 1), ('F5', 5.7, 1.6)]; [put(brass([hz(a)], d * K * .94, 0.50, 0.02, 0.05, 3400), 39.32 + b * K, 1.0, -0.1) for a, b, d in fan]; put(brass(['A#2', 'F3', 'D4', 'F4'], 1.0, 0.42, 0.03, 0.2, 2200), 39.32); put(brass(['F2', 'C3', 'A3', 'D#4'], 0.55, 0.38, 0.03, 0.12, 2200), 40.07); put(brass(['A#2', 'F3', 'D4', 'A#4'], 1.0, 0.46, 0.03, 0.25, 2400), 40.40); [put(timp(hz(a), g), b) for a, b, g in (('A#2', 39.32, .5), ('F2', 39.92, .3), ('F2', 40.07, .4), ('A#2', 40.40, .5), ('A#2', 41.0, .42))]; sq(['A#2', 'F3', 'D4', 'F4', 'A#4'], 40.40, 1.05, 0.30, 0.06, 0.12, 2400); put(cymbal(0.14, 1.6), 39.32); put(cymbal(0.14, 1.4), 40.40)
# 21. nobody breathes
put(tremolo(['D5', 'D#5'], 0.46, 0.14, 14, 5200, 0.12, 0.02), 41.62); [put(timp(hz('D2') * 2, 0.24), a) for a in (41.64, 41.86)]; put(pad(['D3', 'A3', 'F#4'], 0.8, 0.20, 0.05, 0.2), 42.24); hrp(['D4', 'F#4', 'A4', 'C5', 'D5'], 42.5, 0.08, 0.15, 1.4)
# 22. nine stones, nine notes
[put(celesta(hz(a), 1.8, 0.20 + .008 * j), 42.98 + 0.075 * j, 1.0, -0.4 + .1 * j) for j, a in enumerate(['G4', 'A4', 'B4', 'D5', 'E5', 'G5', 'A5', 'B5', 'D6'])]; [put(harp(hz(a), 1.6, 0.17), 42.98 + 0.075 * j, 1.0, 0.4 - .1 * j) for j, a in enumerate(['G3', 'A3', 'B3', 'D4', 'E4', 'G4', 'A4', 'B4', 'D5'])]; sq(['G2', 'D3', 'B3', 'E4'], 43.0, 1.2, 0.20, 0.25, 0.2, 1900); put(swell_cym(0.7, 0.14), 43.6)
# 23. the great star
sq(['C3', 'G3', 'E4', 'G4', 'B4'], 44.24, 0.95, 0.34, 0.12, 0.2, 2400); sq(['D3', 'A3', 'F#4', 'C5'], 45.12, 0.78, 0.34, 0.10, 0.15, 2400); tune(vln, [('E4', 0, 1), ('G4', 1, 1), ('C5', 2, 1), ('B4', 3, 1.5), ('A4', 4.5, .5), ('D5', 5, 1.4)], 44.26, 0.40, 0.255, 0.15); tune(horn, [('G3', 0, 2), ('E4', 2, 2), ('D4', 4, 2.3)], 44.26, 0.28, 0.255, -0.2); hrp(['C4', 'E4', 'G4', 'B4', 'E5', 'G5', 'B5'], 44.28, 0.055, 0.19, 1.8); cel([('G6', 0, .9), ('B6', 1, .8)], 44.62, 0.15, 0.16); put(timp(hz('C3'), 0.32), 44.24)
# 24. home, in the major; and one last tiptoe out
E = 0.44; tune(vln, TM, 45.94, 0.34, E, 0.15); tune(horn, TM, 45.94, 0.26, E, -0.2, LO); sq(['G2', 'D3', 'B3', 'G4'], 45.92, 1.05, 0.28, 0.10, 0.2, 2100); sq(['D3', 'A3', 'F#4'], 46.98, 0.5, 0.26, 0.08, 0.1, 2000); sq(['G2', 'D3', 'B3', 'D4'], 47.46, 1.3, 0.28, 0.08, 0.5, 2000); put(timp(hz('G2'), 0.36), 45.94); put(timp(hz('G2'), 0.32), 47.46); hrp(['G3', 'B3', 'D4', 'G4', 'B4', 'D5', 'G5'], 47.48, 0.055, 0.17, 1.8)
q = 0.30; creep(48.18, 4, q, ['G2', 'D3'], 0.28, 0.07); tune(clar, cut(TM, 0, 3.6), 48.18, 0.24, 0.36, 0.12); stab(['G2', 'D3', 'B3', 'G4'], 49.62, 0.42); put(glock(hz('G6'), 1.0, 0.08), 49.64); put(pbell(hz('G4'), 1.0, 0.07), 49.64)
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.0), (50.1, 1.0), (50.42, 0.0), (50.6, 0.0)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
OUT = [(4.5, 9.0, 1), (17.8, 19.4, .8), (24.5, 28.35, 1)]; bed(air(70, 650), OUT, 0.0056, -0.35); bed(air(90, 1400), OUT, 0.0038, 0.35)   # open air
INS = [(-0.3, 4.6, 1), (8.95, 17.85, 1), (19.3, 24.65, 1), (28.3, 50.3, 1)]; bed(air(60, 420), INS, 0.0050, 0.1); bed(room(DUR, 34)[:N], INS, 0.0034, -0.2)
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


# ================= THE REPUBLIC OF MINERVA: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, in F. One cocky little tune does all the work: on ukulele and lap steel for the daydream, on far too much brass for
# the Republic, with the wind let out of it when the sea comes back, and home again for the last question. Tonga gets hollow-log drums, low
# brass and a small marching band in B flat. (A 1970s film-caper sound; it does not quote any real anthem or any Tongan music.)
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

def steamhorn(d=1.6, vel=1.0, f=116): n = int(d * SR); t = tt(n); return vel * norm(sum(np.sin(2 * np.pi * f * h * t * (1 + .0008 * np.sin(5 * t))) / h ** .8 for h in (1, 1.5, 2, 3, 4, 5)) + .15 * filt(np.random.default_rng(6).standard_normal(n), 150, 1200)) * np.minimum(1, t / .14) * np.clip((d - t) / .35, 0, 1)
def canvas(d, vel=1.0, seed=4): r = np.random.default_rng(seed); n = int(d * SR); return vel * norm(filt(r.standard_normal(n), 220, 2800) * np.clip(filt(r.standard_normal(n), 5, 16) * 9, 0, 2.4))   # muslin rippling
def steps1(ts, vol, pan=0.0, seed=0): [fx.add(boot(1.0, 340 + seed + j % 9), a, vol * (.8 + .4 * hsh(j, seed)), pan) for j, a in enumerate(ts)]
B = 0.6
W0 = lambda d, seed=21, f=520: fade(wind(d, 1.0, seed, f), 0.12, 0.15)
low = lambda x, f=420: norm(filt(x, 30, f))
def rumble(d, vel=1.0, seed=7, hi=170): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); g = np.clip(0.7 + 6 * filt(r.standard_normal(n), 1, 5), 0.25, 2.2); return vel * norm(filt(r.standard_normal(n), 28, hi) * g + 0.25 * filt(r.standard_normal(n), hi, 900) * g)
gasp = lambda vel=1.0, seed=9: shaped(crowd(0.7, 1.0, seed), [(0, 0), (.12, 1), (.7, 0)]) * vel

def coin(vel=1.0, seed=1):   # a silver rupee
    r = np.random.default_rng(seed); n = int(0.42 * SR); t = tt(n); f = r.uniform(3300, 4100); return vel * norm(sum(a * np.sin(2 * np.pi * f * m * t + k) * np.exp(-t * q) for k, (m, a, q) in enumerate(((1, 1, 13), (1.53, .6, 17), (2.31, .35, 24)))) + .5 * filt(r.standard_normal(n), 2500, 9000) * np.exp(-t * 170))
def dig(vel=1.0, seed=1):   # a hoe going into dry soil
    r = np.random.default_rng(seed); n = int(0.34 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 88 * t) * np.exp(-t * 30) + .7 * filt(r.standard_normal(n), 300, 3600) * np.exp(-t * 20) * np.minimum(1, t / .004))
def sand(vel=1.0, seed=1): r = np.random.default_rng(seed); n = int(0.17 * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 250, 3200) * np.sin(np.pi * np.clip(t / .17, 0, 1)) ** 1.5 + .5 * np.sin(2 * np.pi * 80 * t) * np.exp(-t * 45))
def sands(t0, n, dt, vol, pan=0.0, seed=0): [fx.add(sand(1.0, seed + j), t0 + dt * j + .012 * hsh(j, seed), vol * (.8 + .4 * hsh(j, seed + 1)), pan + .08 * (-1) ** j) for j in range(n)]
def thunder(vel=1.0, seed=2): r = np.random.default_rng(seed); n = int(2.2 * SR); t = tt(n); g = np.exp(-t * 1.5) * np.clip(.6 + 5 * filt(r.standard_normal(n), 1, 7), .2, 2); return vel * norm(1.1 * filt(r.standard_normal(n), 30, 160) * g + .5 * filt(r.standard_normal(n), 160, 900) * g * np.exp(-t * 2) + .9 * filt(r.standard_normal(n), 700, 7000) * np.exp(-t * 26))
def seagull(vel=1.0, seed=1):   # a gull calling twice, a long way off
    r = np.random.default_rng(seed); a = gull(1.0, r.uniform(.3, .42)); b = gull(.8, r.uniform(.2, .3)); g = np.zeros(int(r.uniform(.05, .12) * SR)); return vel * norm(filt(np.concatenate([a, g, b]), 700, 4500))
def key(vel=1.0, seed=1):   # one typewriter key: the type bar on the platen, the lever coming back
    r = np.random.default_rng(seed); n = int(0.085 * SR); t = tt(n); x = filt(r.standard_normal(n), 900, 7500) * np.exp(-t * 130) + .55 * np.sin(2 * np.pi * r.uniform(270, 340) * t) * np.exp(-t * 75); i = int(.036 * SR); x[i:] += .3 * filt(r.standard_normal(n - i), 1800, 8000) * np.exp(-t[:n - i] * 190); return vel * norm(x)
def ding(vel=1.0, f=2350): n = int(0.9 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9))
def ratchet(d, vel=1.0, seed=2, rate=62): r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n + 900); [x.__setitem__(slice(i, i + 800), x[i:i + 800] + r.uniform(.5, 1) * filt(r.standard_normal(800), 1200, 7000) * np.exp(-tt(800) * 420)) for i in (np.arange(0, d, 1 / rate) * SR).astype(int) if i < n]; return vel * norm(x[:n])
def shutterdown(vel=1.0, seed=3):   # a roll-down shutter: slats over the guide, then the bang on the counter
    r = np.random.default_rng(seed); a = ratchet(0.24, 1.0, seed, 85) * np.linspace(.4, 1, int(.24 * SR)); n = int(0.42 * SR); t = tt(n); b = norm(np.sin(2 * np.pi * np.cumsum(120 * (1 + .8 * np.exp(-t * 50))) / SR) * np.exp(-t * 22) + .7 * filt(r.standard_normal(n), 300, 4500) * np.exp(-t * 30) + .25 * np.sin(2 * np.pi * 720 * t) * np.exp(-t * 18)); return vel * np.concatenate([.42 * a, b])
def wade(vel=1.0, seed=1): r = np.random.default_rng(seed); n = int(0.42 * SR); t = tt(n); k = t / .42; return vel * norm(filt(r.standard_normal(n), 250, 3600) * np.sin(np.pi * k) ** 1.4 * (.6 + .4 * np.sin(2 * np.pi * 21 * t + seed)) + .35 * np.interp(tt(n), tt(n), bubbles(0.42, 1.0, 30)[:n]))
def splash(d=0.9, vel=1.0, seed=2, hi=7000): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 160, 1500) * np.exp(-t * 6) + .8 * filt(r.standard_normal(n), 1200, hi) * np.minimum(1, t / .03) * np.exp(-t * 4.2))
def bigwave(d=2.2, hit=.95, vel=1.0, seed=5):   # one wave: a low rush building, the break, the hiss running back
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); up = np.clip(t / hit, 0, 1) ** 2.4; dn = np.exp(-np.clip(t - hit, 0, 9) * 3.0); hs = np.clip((t - hit) / .08, 0, 1) * np.exp(-np.clip(t - hit, 0, 9) * 2.1)
    return vel * norm(filt(r.standard_normal(n), 45, 420) * up * dn * 1.6 + .8 * filt(r.standard_normal(n), 300, 2600) * up * dn + .75 * filt(r.standard_normal(n), 1600, 9000) * hs)
def diesel(d, vel=1.0, rate=7.4, seed=6):   # a tug's slow engine
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n + 9000); [x.__setitem__(slice(i, i + 6000), x[i:i + 6000] + r.uniform(.8, 1) * (np.sin(2 * np.pi * 62 * tt(6000)) * np.exp(-tt(6000) * 30) + .4 * filt(r.standard_normal(6000), 90, 700) * np.exp(-tt(6000) * 38))) for i in (np.arange(0, d, 1 / rate) * SR).astype(int)]; return vel * norm(x[:n])
def sandpour(d, vel=1.0, seed=7): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 700, 8000) * (.75 + .25 * filt(r.standard_normal(n), 3, 14) / .03).clip(.3, 1.6) + .5 * filt(r.standard_normal(n), 90, 420))
def neon(d, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm(filt(np.sign(np.sin(2 * np.pi * 120 * t)), 240, 3000)) * (.8 + .2 * np.sin(2 * np.pi * 3.1 * t))
def coinring(vel=1.0, f=2900): n = int(1.1 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .6 * np.sin(2 * np.pi * f * 1.51 * t) * np.exp(-t * 7) + .3 * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t * 11)) * np.minimum(1, t / .0012)
# 1. a pole goes into the sand, a flag opens
fx.add(fade(waves(2.3, 1.0, 2.4, 5, 2200), 0.05, 0.2), 0.0, 0.020, -0.3); fx.add(W0(2.3, 21, 480), 0.0, 0.020, 0.3); fx.add(whoosh(0.28, 1.0), 0.03, 0.030); fx.add(dig(1.0, 5), 0.29, 0.150); fx.add(low(thud(1.0, 21, 95), 600), 0.29, 0.170); fx.add(sand(1.0, 6), 0.34, 0.050, 0.1); fx.add(shaped(canvas(0.95, 1.0, 5), [(0, .2), (.12, 1), (.45, .8), (.95, .1)]), 0.42, 0.050, 0.2); fx.add(shaped(canvas(1.1, 1.0, 6), [(0, .3), (.4, .7), (1.1, .1)]), 1.18, 0.016, 0.2); [fx.add(seagull(1.0, s), a, 0.009, q) for a, s, q in ((0.72, 1, -.6), (1.75, 2, .6))]
# 2. a toy flag on a toy island
fx.add(silk(0.35, 1.0, 61), 2.42, 0.018, 0.1); fx.add(tap(1.0), 3.27, 0.040, 0.15); fx.add(low(thud(1.0, 22, 240), 900), 3.28, 0.040, 0.15); fx.add(silk(0.3, 1.0, 62), 3.55, 0.012, 0.2)
# 3. the reef from the air
fx.add(W0(2.9, 23, 380), 4.12, 0.034, 0.1); fx.add(fade(low(waves(2.8, 1.0, 2.2, 16, 1200), 1100), 0.3, 0.3), 4.2, 0.018); [fx.add(seagull(1.0, s), a, 0.008, q) for a, s, q in ((4.75, 3, .5), (6.1, 4, -.5))]
# 4. Las Vegas after dark
fx.add(neon(1.6, 1.0) * seg(int(1.6 * SR), .06, .1), 7.12, 0.0032, 0.3); fx.add(fade(murmur(1.6, 1.0, 5, 6), 0.2, 0.2), 7.12, 0.006, -0.3); fx.add(shaped(low(wind(1.6, 1.0, 24, 300), 700), [(0, .3), (.8, 1), (1.6, .3)]), 7.12, 0.014); fx.add(silk(0.3, 1.0, 63), 7.98, 0.010)
# 5. the plan
fx.add(shaped(rustle(0.9, 1.0, 260, 900, 7500, 9), [(0, .4), (.4, 1), (.9, .5)]), 8.85, 0.046); fx.add(paper(1.0, 0.3), 9.60, 0.036, 0.2); fx.add(tap(0.9), 9.74, 0.030, -0.2); fx.add(tap(0.9), 9.80, 0.026, 0.3)
# 6. a nation pops up
[fx.add(low(tap(1.0), 1800), 10.77 + .118 * j, 0.034, -.3 + .06 * j) for j in range(10)]; fx.add(shaped(scrape(1.2, 1.0, 12), [(0, .3), (.6, 1), (1.2, 0)]), 10.75, 0.007)
# 7. shutters coming down
[fx.add(shutterdown(1.0, 30 + j), a - 0.17, v, q) for j, (a, v, q) in enumerate(((12.54, .105, -.5), (13.02, .095, .5), (13.68, .080, -.4), (14.28, .070, .4)))]; [fx.add(soft(1.0, 40 + j), 12.40 + 0.32 * j, 0.026, 0.0) for j in range(8)]; fx.add(fade(murmur(2.7, 1.0, 11, 7), 0.15, 0.2), 12.28, 0.008, -0.2)
# 8. standing in the sea
fx.add(fade(waves(2.2, 1.0, 1.9, 9, 2600), 0.08, 0.15), 15.1, 0.026, 0.2); [fx.add(wade(1.0, 50 + j), a, 0.036, q) for j, (a, q) in enumerate(((15.16, -.2), (15.75, .2), (16.45, -.1), (17.0, .1)))]; [fx.add(seagull(1.0, s), a, 0.008, q) for a, s, q in ((15.5, 5, .6), (16.35, 6, -.6))]
# 9. and then under it
fx.add(splash(0.9, 1.0, 12, 5000), 17.28, 0.070); fx.add(low(shaped(whoosh(0.9, 1.0), [(0, 1), (.9, 0)]), 500), 17.30, 0.060); fx.add(bubbles(1.9, 1.0, 22) * seg(int(1.9 * SR), .02, .4), 17.34, 0.040, 0.1); fx.add(low(rumble(2.0, 1.0, 9, 140) * seg(int(2 * SR), .1, .1), 260), 17.3, 0.030)
# 10. a tug drags the sand across the map
fx.add(low(diesel(2.3, 1.0, 7.4), 900) * seg(int(2.3 * SR), .06, .2), 19.38, 0.034, -0.1); fx.add(steamhorn(0.42, 1.0, 175), 19.46, 0.018, -0.4); fx.add(fade(low(waves(2.4, 1.0, 1.5, 17, 1500), 1500), 0.1, 0.2), 19.32, 0.014, 0.2); fx.add(shaped(scrape(2.1, 1.0, 16), [(0, .2), (1.2, 1), (2.1, .4)]), 19.45, 0.006)
# 11. the bucket opens
fx.add(low(rumble(1.85, 1.0, 11, 120) * seg(int(1.85 * SR), .06, .2), 300), 21.76, 0.030, -0.2); fx.add(creak(0.4, 1.0, 190, 31), 21.78, 0.024, 0.1); fx.add(low(thud(1.0, 24, 170), 1300), 21.98, 0.080, 0.1); fx.add(shaped(sandpour(1.62, 1.0), [(0, 0), (.25, .5), (.36, 1), (1.1, .8), (1.62, 0)]), 21.98, 0.078, 0.05); fx.add(low(thud(1.0, 25, 70), 260), 22.30, 0.140); fx.add(shaped(crowd(0.9, 1.0, 14), [(0, 0), (.2, 1), (.9, 0)]), 22.75, 0.010, 0.4)
# 12. land, in a hurry
[fx.add(dig(1.0, 110 + j), 23.70 + 0.118 * j, 0.034 * (.7 + .5 * hsh(j, 3)), -.6 + 1.2 * hsh(j, 5)) for j in range(13)]; [fx.add(sand(1.0, 130 + j), 23.76 + 0.118 * j, 0.022, .6 - 1.2 * hsh(j, 6)) for j in range(13)]; fx.add(shaped(riser(1.6, 1.0, 250, 2600), [(0, .5), (1.6, 1)]), 23.66, 0.012)
# 13. up goes the flag
fx.add(ratchet(0.75, 1.0, 44, 24) * seg(int(.75 * SR), .01, .05), 25.33, 0.020, 0.1); fx.add(shaped(canvas(1.15, 1.0, 8), [(0, .2), (.6, .8), (.8, 1), (1.15, .3)]), 25.38, 0.040, 0.2); fx.add(W0(1.25, 26, 520), 25.3, 0.020, -0.2); fx.add(shaped(crowd(0.75, 1.0, 15), [(0, 0), (.15, 1), (.75, 0)]), 25.95, 0.013, -0.3); fx.add(seagull(1.0, 7), 25.55, 0.008, -0.6)
# 14. their own money
fx.add(silk(0.2, 1.0, 64), 26.68, 0.012); fx.add(shaped(whoosh(0.42, 1.0), [(0, .3), (.2, 1), (.42, .2)]), 27.05, 0.018); fx.add(coinring(1.0, 2900), 27.02, 0.016, 0.1); fx.add(coinring(1.0, 3250), 27.50, 0.026, 0.1); fx.add(tap(0.7), 27.50, 0.016, -0.1)
# 15. the typewriter
[fx.add(key(1.0, 60 + j), 27.88 + .0924 * j, 0.050 * (.8 + .35 * hsh(j, 8)), .14 * (-1) ** j) for j in range(12) if j not in (4, 8)]; [(fx.add(ding(1.0), a - .05, 0.011, 0.4), fx.add(ratchet(0.13, 1.0, 46, 90), a, 0.026, 0.3)) for a in (28.19, 28.57)]
# 16. four letters, four stamps
[(fx.add(stampx(1.0), a, 0.125, .1), fx.add(low(thud(1.0, 70 + j, 80), 420), a, 0.085, .1), fx.add(paper(1.0, 0.24), a + 0.17, 0.034, -.35)) for j, a in enumerate((29.24, 29.72, 30.34, 30.96))]
# 17. the Republic
fx.add(fade(waves(2.5, 1.0, 2.6, 21, 2200), 0.1, 0.2), 31.7, 0.018, 0.3); fx.add(shaped(crowd(1.5, 1.0, 16), [(0, 0), (.3, 1), (1.5, 0)]), 32.55, 0.012, 0.2); fx.add(W0(2.4, 27, 420), 31.75, 0.020, -0.2); fx.add(shaped(canvas(1.4, 1.0, 9), [(0, 0), (.6, .8), (1.4, .4)]), 32.75, 0.012, 0.2); [fx.add(seagull(1.0, s), a, 0.009, q) for a, s, q in ((32.3, 8, .5), (33.6, 9, -.5))]
# 18-19. Tonga: the palace by the sea; the King reads the news
fx.add(fade(waves(2.0, 1.0, 2.4, 22, 1800), 0.1, 0.2), 34.2, 0.013, -0.3); fx.add(W0(1.95, 28, 450), 34.2, 0.018, 0.3); [fx.add(soft(1.0, 80 + j), 34.35 + .42 * j, 0.012, .3) for j in range(4)]; fx.add(fade(rustle(4.2, 1.0, 60, 1200, 6500, 13), 0.3, 0.3), 34.3, 0.0065, -0.5)
fx.add(paper(1.0, 0.3), 36.32, 0.026, 0.1); fx.add(silk(0.3, 1.0, 66), 37.1, 0.012, 0.3); fx.add(paper(1.0, 0.22), 38.05, 0.020, 0.1); fx.add(fade(waves(2.4, 1.0, 2.4, 23, 1500), 0.1, 0.2), 36.18, 0.008, -0.4)
# 20. two red circles
fx.add(shaped(pen(0.96, 1.0, 5), [(0, .7), (.3, 1), (.48, .7), (.7, 1), (.96, .5)]), 38.68, 0.050, 0.1); fx.add(tap(0.9), 39.63, 0.022, 0.1)
# 21. the ship
fx.add(steamhorn(0.95, 1.0, 116.5), 39.90, 0.072, 0.1); fx.add(splash(1.1, 1.0, 14, 4500) * seg(int(1.1 * SR), .15, .3), 39.86, 0.026, -0.3); fx.add(low(diesel(1.1, 1.0, 9), 500) * seg(int(1.1 * SR), .05, .1), 39.9, 0.024)
# 22. one flag down, another up
steps1([41.04 + .267 * j for j in range(6)], 0.022, -0.2, 90); fx.add(ratchet(0.45, 1.0, 47, 26) * seg(int(.45 * SR), .01, .04), 41.02, 0.016, 0.1); fx.add(ratchet(0.85, 1.0, 48, 26) * seg(int(.85 * SR), .01, .04), 41.55, 0.016, 0.1); fx.add(shaped(canvas(0.95, 1.0, 10), [(0, .2), (.6, .9), (.95, .4)]), 41.6, 0.028, 0.2)
# 23. the sea takes it back
fx.add(bigwave(1.7, .75, 1.0, 31), 42.55, 0.060, -0.2); fx.add(bigwave(1.9, .85, 1.0, 32), 43.65, 0.070, 0.2); fx.add(shaped(creak(0.7, 1.0, 130, 81), [(0, .3), (.4, 1), (.7, .3)]), 43.72, 0.024); fx.add(splash(0.9, 1.0, 15), 44.55, 0.060); fx.add(low(thud(1.0, 27, 70), 260), 44.55, 0.060); fx.add(W0(2.9, 33, 430), 42.6, 0.022, 0.3); fx.add(seagull(1.0, 10), 45.0, 0.009, 0.5)
# 24. a country made of sand
fx.add(fade(waves(1.7, 1.0, 1.9, 24, 1900), 0.08, 0.1), 45.5, 0.014, 0.3); fx.add(sand(1.0, 150), 46.38, 0.050, 0.05); fx.add(tap(0.6), 46.40, 0.018, 0.05); fx.add(seagull(1.0, 11), 45.9, 0.008, -0.5)
# 25. here comes the sea
fx.add(bigwave(2.4, 1.0, 1.0, 34), 47.60, 0.200, -0.15); fx.add(low(thud(1.0, 28, 62), 220), 48.60, 0.170); fx.add(splash(1.0, 1.0, 16), 48.62, 0.090, 0.1); fx.add(shaped(sandpour(0.7, 1.0, 8), [(0, 1), (.7, 0)]), 48.72, 0.024, -0.3); fx.add(bubbles(0.8, 1.0, 14), 49.05, 0.010); fx.add(fade(waves(1.0, 1.0, 1.9, 25, 1900), 0.05, 0.3), 47.2, 0.012, 0.3)
# 26. anywhere in the world
fx.add(shaped(ratchet(1.5, 1.0, 49, 20), [(0, .9), (1.5, .2)]), 49.72, 0.009, 0.3); fx.add(fade(waves(5.8, 1.0, 2.9, 26, 1900), 0.2, 0.6), 49.55, 0.013, -0.3); fx.add(fade(rustle(5.6, 1.0, 45, 1200, 6500, 15), 0.4, 0.6), 49.6, 0.005, 0.5); [fx.add(seagull(1.0, s), a, 0.007, q) for a, s, q in ((50.6, 12, .6), (53.0, 13, -.6))]
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.0), (54.7, 1.0), (55.15, 0.0), (55.4, 0.0)]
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
def sq(ch, t0, d, v=0.2, a=0.1, r=0.3, b=1800): st(ch, t0, d, v, a, r, b)
def arp(chs, t0, step, vel=0.2, fn=pizz, pan=0.25):   # broken chords: one list of notes per chord
    j = 0
    for c in chs:
        for q in c: put(fn(hz(q), vel=vel * (1.15 if j % 4 == 0 else .85)), t0 + j * step, 1.0, pan * (-1) ** j); j += 1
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
def uke(f, d=0.7, v=0.2): x = pluck(f, d, .42, .991); y = x + .22 * pluck(f * 2.002, d, .3, .985)[:len(x)]; return v * norm(filt(y, 190, 5600, 2)) * seg(len(x), .001, .12)   # short nylon strings on a small box
CH = {'F': ['A4', 'C4', 'F4', 'A4'], 'C': ['G4', 'C4', 'E4', 'C5'], 'C7': ['G4', 'C4', 'E4', 'A#4'], 'Bb': ['A#4', 'D4', 'F4', 'A#4'], 'Dm': ['A4', 'D4', 'F4', 'A4'], 'Gm': ['G4', 'D4', 'G4', 'A#4'], 'G7': ['G4', 'D4', 'F4', 'B4'], 'Fm': ['G#4', 'C4', 'F4', 'C5'], 'F6': ['A4', 'D4', 'F4', 'C5'], 'Csus': ['G4', 'C4', 'F4', 'C5'], 'Db': ['G#4', 'C#4', 'F4', 'G#4'], 'Am': ['A4', 'C4', 'E4', 'A4']}
def stru(c, at, v=0.2, up=False, d=0.7, dt=0.011):   # one strum, thumb down or finger up
    q = CH[c][::-1] if up else CH[c]
    for k, n_ in enumerate(q): put(uke(hz(n_), d, v * (.85 if up else 1) * (1 - .07 * k)), at + dt * k, 1.0, -.30 + .05 * k)
def ukr(t0, t1, cs, n, v=0.2, pat='D.DUxUDU'):   # n strokes across the span; x is a palm-muted chuck
    s = (t1 - t0) / n
    for j in range(n):
        c = cs[min(len(cs) - 1, j * len(cs) // n)]; p = pat[j % len(pat)]; a = t0 + j * s
        if p == 'x': stru(c, a, v * .8, False, .07, .006)
        elif p != '.': stru(c, a, v * (1.12 if j % 4 == 0 else .85), p == 'U', max(.35, s * 2.4))
def smooth_(x, k):   # a running average, twice: a soft-cornered glide
    for _ in range(2): h = max(1, k // 2); c = np.cumsum(np.concatenate([[0.0], np.pad(x, (h, h), 'edge')])); x = ((c[h:] - c[:-h]) / h)[h // 2:h // 2 + len(x)]
    return x
def stl(seq, t0, bt=0.4, vel=0.25, pan=0.18, sl=0.10):   # a lap steel guitar: picked notes with the bar sliding from one to the next
    T1 = max(b + d for q, b, d in seq) * bt; n = int((T1 + .5) * SR); t = tt(n); fr = np.zeros(n); g = np.zeros(n)
    for q, b, d in seq: i = int(b * bt * SR); fr[i:] = np.log2(hz(q)); e = t[:n - i]; g[i:] = np.maximum(g[i:] * np.exp(-e * 60), np.minimum(1, e / .007) * np.exp(-e * 1.5) * np.clip((d * bt + .10 - e) / .10, 0, 1))
    fr = smooth_(fr, int(sl * SR)); g = smooth_(np.where(g < 1e-6, 0, g), int(.006 * SR))
    f = 2 ** (fr + .0075 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - .12) / .3, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(ph) + .55 * np.sin(2 * ph + .3) + .30 * np.sin(3 * ph) + .16 * np.sin(4 * ph) + .07 * np.sin(5 * ph)
    put(vel * norm(filt(x * g, 150, 4800, 2)), t0, 1.0, pan)
def vibe(f, d=1.8, v=0.15): n = int(d * SR); t = tt(n); return v * norm((np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + .25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 9)) * (.8 + .2 * np.sin(2 * np.pi * 4.6 * t))) * np.minimum(1, t / .002)
def logd(vel=0.2, f=196.0): n = int(0.45 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 11) + .5 * np.sin(2 * np.pi * f * 1.51 * t) * np.exp(-t * 16) + .3 * filt(nz(n), 400, 3200) * np.exp(-t * 110))   # a hollow-log drum
def wah(q0, q1, at, d, v=0.3):   # a muted trombone being sorry about it
    n = int((d + .06) * SR); t = tt(n); f = hz(q0) * (hz(q1) / hz(q0)) ** (np.clip((t - d * .35) / (d * .5), 0, 1)); s = 2 * ((np.cumsum(f * (1 + .006 * np.sin(2 * np.pi * 5.5 * t))) / SR) % 1) - 1; k = .5 - .5 * np.cos(2 * np.pi * np.clip(t / d, 0, 1)); put(v * norm(filt(s, 120, 700, 2) * (1 - k) + 1.3 * filt(s, 350, 2300, 2) * k) * np.minimum(1, t / .03) * np.clip((d + .06 - t) / .08, 0, 1), at, 1.0, -.12)
def bs(seq, t0, bt, v=0.34, d=0.6): [put(pizz(hz(q), vel=v, dur=d), t0 + b * bt, 1.0, -.05) for b, q in seq]
def br(seq, t0, bt, v=0.3, pan=0.0, b=2600): [put(brass([hz(q)], d * bt * .92, v, .03, min(.12, d * bt * .3), b), t0 + s * bt, 1.0, pan) for q, s, d in seq]
def drums(t0, t1, n, pat, v=0.16):   # b deep drum, s snare tap, S accent, r ruff
    s = (t1 - t0) / n
    for j in range(n):
        p = pat[j % len(pat)]; a = t0 + j * s
        if p == 'b': put(bdrum(v * 1.7), a)
        if p in 'sS': put(tabor(v * (1.1 if p == 'S' else .62), False, j), a, 1.0, .2)
        if p == 'r': [put(tabor(v * (.35 + .12 * k), True, j + k), a + s / 3 * k, 1.0, .2) for k in range(3)]
tr = lambda seq, k: [(q[:-1] + str(int(q[-1]) + k), b, d) for q, b, d in seq]
# ---- the Republic's tune, in F: a cocky little rise, its answer, and a way home (4 beats each)
T1 = [('C4', 0, .5), ('D4', .5, .5), ('F4', 1, 1), ('A4', 2, .5), ('G4', 2.5, .5), ('F4', 3, 1)]
T2 = [('D4', 0, .5), ('F4', .5, .5), ('G4', 1, 1), ('C5', 2, .5), ('A4', 2.5, .5), ('G4', 3, 1)]
T3 = [('A4', 0, .5), ('A#4', .5, .5), ('C5', 1, 1), ('A4', 2, .5), ('G4', 2.5, .5), ('F4', 3, 1)]
TM = [('C4', 0, .5), ('C#4', .5, .5), ('F4', 1, 1), ('G#4', 2, .5), ('G4', 2.5, .5), ('F4', 3, 1)]   # the same tune with the wind out of it
# 1. a flag on a beach
[stru('C7', .02 + .055 * j, .16 + .03 * j, j % 2 == 1, .3, .007) for j in range(5)]; put(boom(1.8, .55, 62, 38), .29); put(timp(hz('F2'), .45), .30); [put(brass([hz(a), hz(b)], d, .34, .02, .08, 2900), s) for a, b, s, d in (('C4', 'A3', .42, .13), ('F4', 'C4', .58, .13), ('A4', 'F4', .74, .13), ('C5', 'A4', .90, .42))]; put(cymbal(.16, 1.4), .90); ukr(1.06, 2.22, ['F', 'C7'], 8, .34); bs([(0, 'F2'), (1, 'C2'), (2, 'C2'), (3, 'E2')], 1.06, .29); stl(T1, 1.06, .285, .36)
# 2. a rich man with a small flag
ukr(2.27, 4.12, ['Dm', 'G7', 'C7'], 12, .26, 'D.xUD.xUDUxU'); bs([(0, 'D2'), (1, 'A2'), (2, 'G2'), (3, 'D2'), (4, 'C2'), (5, 'E2')], 2.27, .3083); tune(clar, [('A4', 0, .5), ('G#4', .5, .25), ('A4', .75, .5), ('F4', 1.5, .5), ('G4', 2, .5), ('F#4', 2.5, .25), ('G4', 2.75, .4)], 2.27, .26, .3083, .15); cel([('F6', 0, .8), ('A6', .3, .7), ('C7', .6, .9)], 3.28, .13, .25, .2); tune(clar, [('E4', 0, .5), ('G4', .5, .5), ('A#4', 1, .5), ('C5', 1.5, .5)], 3.50, .24, .3083, .15)
# 3. a very small reef in a very large ocean
hrp(['F3', 'C4', 'F4', 'A4', 'C5', 'F5'], 4.13, .05, .20, 1.7); sq(['F2', 'C3', 'A3', 'F4'], 4.16, 1.40, .30, .25, .2, 2200); sq(['A#1', 'F2', 'D3', 'A#3', 'F4'], 5.62, .72, .30, .1, .15, 2200); sq(['C2', 'G2', 'E3', 'A#3'], 6.36, .70, .30, .1, .1, 2200); stl(T1, 4.18, .366, .44); stl(T2, 5.62, .366, .44); ukr(4.16, 7.08, ['F', 'F', 'Bb', 'C7'], 16, .15, 'D.DUD.DU'); bs([(0, 'F2'), (2, 'C2'), (4, 'A#1'), (6, 'C2')], 4.16, .366, .34, .9)
# 4. Las Vegas
[put(vibe(hz(q), 1.6, .15), 7.12 + .02 * k, 1.0, .3 - .12 * k) for k, q in enumerate(['F3', 'A3', 'C4', 'E4'])]; [put(vibe(hz(q), 1.4, .15), 7.95 + .02 * k, 1.0, .3 - .12 * k) for k, q in enumerate(['F3', 'A3', 'B3', 'E4'])]; bs([(0, 'D2'), (1, 'F2'), (2, 'G2'), (3, 'B2')], 7.12, .4125, .44, .8); [put(hat(.055 * (1.3 if j % 3 == 0 else .7)), 7.12 + .4125 * (j // 3 * 1 + (.66 if j % 3 == 2 else 0)) if j % 3 != 1 else 7.12 + .4125 * (j // 3), 1.0, .35) for j in range(12) if j % 3 != 1]; [put(brushes(.10), 7.12 + .4125 * j, 1.0, -.3) for j in (1, 3)]; tune(clar, [('E5', 1.0, .5), ('D5', 1.5, .3), ('C5', 2.0, .5), ('A4', 2.66, .3), ('B4', 3.0, .8)], 7.12, .17, .4125, .2)
# 5. the strange plan
creep(8.80, 6, .29, ['D2', 'A#1', 'A1'], .46, .09); stl([('D3', 0, 1), ('D4', 1, 1.4)], 8.86, .43, .26, .1, .42); tune(bassoon, [('D3', 0, .5), ('E3', .5, .5), ('F3', 1, .8), ('A3', 2, .5), ('G#3', 2.5, .4), ('A3', 3, .5), ('C#4', 3.5, .4), ('D4', 4, .8), ('A3', 5, .7)], 8.80, .28, .29, -.2); stab(['D4', 'F4', 'A4'], 9.96, .22); stab(['C#4', 'E4', 'A4'], 10.25, .22)
# 6. build a nation
[put(mar(hz(q), .24 + .012 * j), 10.77 + .118 * j, 1.0, -.35 + .07 * j) for j, q in enumerate(['F4', 'G4', 'A4', 'C5', 'D5', 'F5', 'G5', 'A5', 'C6', 'F6'])]; ukr(10.60, 12.22, ['F', 'Bb', 'C7'], 12, .22, 'D.DUDU'); bs([(0, 'F2'), (1, 'A2'), (2, 'A#2'), (3, 'D3'), (4, 'C3'), (5, 'E2')], 10.60, .27); st(['F3', 'A3', 'C4'], 10.6, 1.5, .15, .5, .1, 1900); cel([('C7', 0, .8), ('F7', .4, .7)], 11.97, .10, .3)
# 7. no taxes, hardly any government
q = .285; bs([(j, ['F2', 'C2', 'F2', 'C2', 'A#1', 'F2', 'C2', 'G2', 'F2', 'C2'][j]) for j in range(10)], 12.27, q, .40, .5); [stru(['F', 'F', 'Bb', 'C7', 'F'][j // 2], 12.27 + q * (j + .5), .24, True, .22, .006) for j in range(10)]; tune(clar, T1 + [(a, b + 4, d) for a, b, d in T2], 12.27, .26, q, .2); [(put(woodblock(.20, 620 - 60 * j), a), put(brass([hz(x), hz(y)], .12, .30, .01, .05, 2300), a, 1.0, .2 * (-1) ** j)) for j, (a, x, y) in enumerate(((12.54, 'F3', 'C4'), (13.02, 'E3', 'C4'), (13.68, 'D3', 'A#3'), (14.28, 'C3', 'A3')))]; stru('F', 14.84, .30, False, .25)
# 8. one problem
wah('A#3', 'A3', 15.70, .42, .34); wah('G#3', 'E3', 16.20, .62, .30); st(['F2', 'C3', 'G#3'], 15.12, 2.1, .15, .4, .15, 1100); [put(pizz(hz(q), vel=.30), a, 1.0, -.1) for q, a in (('F2', 15.14), ('C2', 15.70), ('C#2', 16.25), ('C2', 16.80))]; [put(uke(hz(q), .5, .16), 16.62 + .16 * j, 1.0, .3) for j, q in enumerate(['C5', 'G#4', 'F4', 'C4'])]
# 9. under water
stl([('C5', 0, 1), ('C4', 1, 1)], 17.28, .45, .20, .1, .60); put(pad(['C#3', 'F3', 'G#3', 'C4'], 1.95, .34, .15, .2), 17.32); hrp(['C#4', 'F4', 'G#4', 'C5', 'D#5', 'G#5', 'C6'], 17.45, .12, .15, 1.6); cel([('G#6', 0, .7), ('F6', 1, .6), ('C6', 2, .6), ('D#6', 3, .7)], 18.0, .12, .28, -.2); put(filt(boom(1.8, .4, 54, 34), 30, 200), 17.30)
# 10. sand, by barge
q = .304; drums(19.31, 21.74, 16, 'b.s.b.ssb.s.b.rs', .13); bs([(j, ['F2', 'C2', 'F2', 'A2', 'A#2', 'F2', 'C2', 'E2'][j]) for j in range(8)], 19.31, q, .42, .5); tune(horn, T1 + [(a, b + 4, d) for a, b, d in T2], 19.31, .34, q, -.1); ost(19.31, 21.74, ['F2', 'F2', 'A#2', 'C2'], q / 2, .20, .3, (0, 7, 12, 7), 1700); ukr(19.31, 21.74, ['F', 'F', 'Bb', 'C7'], 16, .14, '..U...U.')
# 11. the drop
put(troll(hz('C2') * 2, .55, .2, .8, 18), 21.77); put(rev_cymbal(.5, .12), 21.80); put(boom(2.0, .60, 60, 34), 22.29); put(timp(hz('A#1') * 2, .55), 22.30); put(brass(['A#2', 'F3', 'A#3', 'D4', 'F4'], 1.0, .50, .03, .3, 2500), 22.30); put(cymbal(.17, 1.4), 22.30); ost(22.36, 23.64, ['A#1', 'C2'], .107, .28, .4, (0, 12, 7, 12), 1900); tune(horn, [('D4', 0, 1), ('F4', 1, 1), ('G4', 2, 1.3)], 22.48, .30, .36, -.15)
# 12. land, in a hurry
[put(mar(hz(q), .19 + .006 * j, .4), 23.67 + .0815 * j, 1.0, .3 * (-1) ** j) for j, q in enumerate(['C5', 'E5', 'G5', 'E5', 'C5', 'E5', 'A#5', 'G5', 'D5', 'F5', 'A5', 'F5', 'E5', 'G5', 'A#5', 'G5', 'A5', 'B5', 'C6', 'E6'])]; drums(23.67, 25.29, 16, 'bsssSsssbsssSsrr', .13); st(['C2', 'G2', 'E3', 'A#3', 'C4'], 23.66, 1.5, .24, 1.1, .05, 2300); ukr(23.67, 25.29, ['C', 'C7'], 16, .18, 'DUxUDUxU')
# 13. a flag of their own
q = .295; put(cymbal(.18, 1.6), 25.32); put(timp(hz('F2'), .5), 25.32); br(T1, 25.32, q, .46); br([('A3', 0, .5), ('A#3', .5, .5), ('C4', 1, 1), ('C4', 2, 1), ('A3', 3, 1)], 25.32, q, .30, -.2); put(timp(hz('C2') * 2, .4), 25.32 + 2 * q); ukr(25.32, 26.5, ['F', 'C7', 'F'], 8, .24); drums(25.32, 26.5, 8, 'b.srb.S.', .15); st(['F2', 'C3', 'F3', 'A3'], 25.32, 1.1, .2, .05, .1, 2200)
# 14. their own money
[put(vibe(hz(q), 1.3, .12), 26.58, 1.0, .25 - .1 * k) for k, q in enumerate(['A#3', 'D4', 'F4', 'A4'])]; cel([('F6', 0, .7), ('A6', 1, .7), ('D7', 2, .7)], 26.62, .14, .14, -.1); [put(glock(hz(q), 1.0, .085), 27.05 + .056 * j, 1.0, -.3 + .08 * j) for j, q in enumerate(['C6', 'D6', 'E6', 'F6', 'G6', 'A6', 'A#6', 'C7'])]; put(glock(hz('F7'), 1.2, .13), 27.51, 1.0, .2); [put(vibe(hz(q), 1.0, .12), 27.20, 1.0, .25 - .1 * k) for k, q in enumerate(['C4', 'E4', 'G4', 'A#4'])]; bs([(0, 'A#1'), (1, 'C2')], 26.58, .62, .36, .8)
# 15. dear neighbours
s = .0924; [put(pizz(hz(q), vel=.20 * (1.3 if j % 4 == 0 else .8)), 27.88 + s * j, 1.0, .25 * (-1) ** j) for j, q in enumerate(['D4', 'A4', 'F4', 'A4', 'D4', 'A4', 'E4', 'A4', 'C#4', 'A4', 'E4', 'A4'])]; bs([(0, 'D2'), (4, 'D2'), (8, 'A1')], 27.88, s, .38, .5); tune(clar, [('D5', 0, 3), ('C#5', 4, 2), ('D5', 6, 2), ('E5', 8, 3.4)], 27.88, .20, s, .15)
# 16. stamp, stamp, stamp, stamp
[(put(brass(c, .20 + .04 * j, .40 + .04 * j, .015, .07, 2500), a), put(timp(hz(r) * 2, .40 + .05 * j), a)) for j, (a, r, c) in enumerate(((29.24, 'D2', ['D3', 'A3', 'D4', 'F4']), (29.72, 'G1', ['G2', 'D3', 'A#3', 'G4']), (30.34, 'A#1', ['A#2', 'F3', 'D4', 'A#4']), (30.96, 'C2', ['C3', 'G3', 'E4', 'C5'])))]; ost(29.28, 31.66, ['D2', 'G1', 'A#1', 'C2'], .0775 * 2, .22, .5, (0, 12, 7, 12), 1600); drums(29.24, 31.0, 11, 's.ss.sss.ss', .09); put(troll(hz('C2') * 2, .66, .25, .8, 19), 31.02); put(swell_cym(.66, .13), 31.02)
# 17. the Republic of Minerva: far more anthem than country
q = .311; put(cymbal(.24, 2.2), 31.72); put(boom(1.8, .40, 60, 36), 31.71); br(T1 + [(a, b + 4, d) for a, b, d in T3], 31.72, q, .56, .05, 2900); br([('A3', 0, 1), ('A3', 1, 1), ('C4', 2, 1), ('A3', 3, 1), ('F4', 4, 1), ('G4', 5, 1), ('E4', 6, 1), ('C4', 7, 1)], 31.72, q, .34, -.25, 2200); [put(brass([hz(x), hz(x) * 1.4983], q * .8, .30, .03, .1, 1500), 31.72 + q * j) for j, x in enumerate(['F2', 'F2', 'D2', 'A2', 'A#1', 'C2', 'C2', 'F2'])]; [put(timp(hz(x) * 2, .42), 31.72 + q * j) for j, x in ((0, 'F1'), (2, 'D2'), (4, 'A#1'), (6, 'C2'), (7, 'F1'))]; sq(['F3', 'C4', 'A4', 'F5'], 31.72, 1.2, .28, .05, .1, 2600); sq(['F3', 'D4', 'A#4', 'F5'], 32.97, .6, .28, .05, .1, 2600); sq(['F3', 'C4', 'A4', 'F5'], 33.90, .28, .30, .04, .1, 2600); drums(31.72, 34.18, 16, 'b.srb.SSb.srbSrS', .16); ukr(31.72, 34.18, ['F', 'Dm', 'Bb', 'C7'], 16, .17, 'D.DUD.DU'); put(cymbal(.16, 1.2), 33.90)
# 18. meanwhile, next door
s = .122; [put(logd(.30 * (1.2 if p == 'X' else .75), 147 if p == 'X' else 196), 34.22 + s * j, 1.0, -.25 if p == 'X' else .25) for j, p in enumerate('X..xX.x.X..xX.xx') if p != '.']; put(boom(2.0, .42, 56, 34), 34.22); low_ = st(['D2', 'A2', 'D3'], 34.22, 1.7, .26, .3, .2, 1200); tune(horn, [('D3', 0, 1), ('F3', 1, 1), ('G3', 2, 1), ('A3', 3, 1.8)], 34.30, .42, .37, -.1)
# 19. the King is not amused
[put(logd(.30 * (1.2 if p == 'X' else .75), 147 if p == 'X' else 196), 36.17 + s * j, 1.0, -.25 if p == 'X' else .25) for j, p in enumerate('X..xX.x.X..xX.x.X.x.') if p != '.']; put(timp(hz('D2'), .5), 36.18); st(['D2', 'A2', 'F3'], 36.18, 1.05, .24, .15, .1, 1300); st(['A#1', 'F2', 'D3'], 37.32, .6, .24, .08, .1, 1300); st(['A1', 'E2', 'C#3', 'G3'], 37.95, .60, .26, .08, .05, 1500); br([('D3', 0, 1), ('F3', 1, .5), ('E3', 1.5, .5), ('D3', 2, 1), ('A#2', 3, 1), ('A2', 4, .5), ('C#3', 4.5, .5), ('E3', 5, .9)], 36.18, .39, .36, -.1, 1500)
# 20. two circles
put(tremolo(['D4', 'F4'], .50, .26, 15, 2800, .12, .04), 38.64); put(tremolo(['E4', 'G4', 'C#5'], .55, .30, 16, 3200, .12, .04), 39.12); ost(38.64, 39.82, ['D2', 'A1'], .118, .30, .4, (0, 12, 1, 12), 1900); put(timp(hz('D2'), .42), 38.64); put(timp(hz('A1') * 2, .46), 39.12); put(troll(hz('A1') * 2, .36, .3, .8, 19), 39.50)
# 21-22. the ferry, the flag and a small brass band
q = .2875; drums(39.88, 41.02, 16, 'SsssSsssSsssrrrr', .13); [put(bdrum(.26), 39.88 + q * j) for j in range(4)]; ost(39.88, 41.0, ['A#1', 'F2'], q / 2, .20, .2, (0, 7, 12, 7), 1500); q = .2667; [put(brass([hz(x)], q * .5, .34, .02, .05, 1700), 41.02 + q * j, 1.0, -.25) for j, x in enumerate(['A#2', 'F2', 'A#2', 'F2', 'C3', 'F2'])]; [put(brass([hz(x), hz(y)], q * .35, .20, .015, .04, 2200), 41.02 + q * (j + .5), 1.0, .25) for j, (x, y) in enumerate((('D4', 'F4'),) * 4 + (('D#4', 'A4'),) * 2)]; br([('F4', 0, .75), ('F4', .75, .25), ('A#4', 1, 1), ('D5', 2, .75), ('C5', 2.75, .25), ('A#4', 3, 1), ('C5', 4, .5), ('D5', 4.5, .5), ('A4', 5, .5), ('A#4', 5.42, .55)], 41.02, q, .50, .1, 3000); drums(41.02, 42.62, 12, 'bsSsbsSsbrSr', .16); put(cymbal(.15, 1.2), 41.02); put(cymbal(.19, 1.5), 42.46); put(timp(hz('A#1') * 2, .45), 42.46)
# 23. gone within months
stl(TM, 42.86, .46, .42, .1, .14); put(pad(['F2', 'C3', 'G#3', 'C4'], 1.75, .30, .4, .3), 42.72); put(pad(['C#3', 'G#3', 'F4'], 1.0, .28, .2, .3), 44.45); [put(uke(hz(q), .9, .17), 42.86 + .46 * j, 1.0, -.3) for j, q in enumerate(['F3', 'C4', 'G#4', 'C4', 'C#4', 'G#4'])]; put(filt(boom(1.6, .36, 52, 32), 30, 220), 44.55); put(pizz(hz('C#2'), vel=.36, dur=.9), 44.56)
# 24. imagine
q = .42; ukr(45.52, 47.2, ['F', 'C7'], 8, .27, 'D.DUxUDU'); tune(clar, T1, 45.52, .25, q, .2); [put(vibe(hz(x), 1.0, .11), 45.52 + q * j, 1.0, .3) for j, x in enumerate(['A4', 'C5', 'A#4', 'E4'])]; bs([(0, 'F2'), (1, 'C2'), (2, 'C2'), (3, 'E2')], 45.52, q, .36, .6); cel([('A6', 0, .8), ('C7', .4, .8)], 46.40, .12, .22, .1)
# 25. here it comes
ukr(47.22, 48.06, ['F', 'Dm'], 4, .24, 'DUDU'); bs([(0, 'F2'), (1, 'D2')], 47.22, .42, .34, .6); ost(47.62, 48.60, ['D2', 'D#2', 'E2'], .10, .24, 1.2, (0, 1, 0, 1), 1700); put(troll(hz('C2') * 2, .80, .1, .9, 18), 47.80); put(rev_cymbal(.7, .16), 47.92); put(boom(1.6, .70, 62, 32), 48.60); put(cymbal(.22, 1.5), 48.62); put(brass(['F2', 'C3', 'F#3', 'B3'], .28, .55, .02, .1, 2500), 48.62); [put(pizz(hz(q), vel=.26), a, 1.0, .1) for q, a in (('C5', 49.02), ('F4', 49.24), ('C4', 49.36))]
# 26. where would you put it?
q = .365; ukr(49.60, 52.52, ['F', 'Dm', 'Bb', 'C7'], 16, .27, 'D.DUxUDU'); stl(T1 + [(a, b + 4, d) for a, b, d in T2], 49.60, q, .42); bs([(0, 'F2'), (1, 'C2'), (2, 'D2'), (3, 'A2'), (4, 'A#2'), (5, 'F2'), (6, 'C2'), (7, 'E2')], 49.60, q, .38, .7); sq(['F3', 'A3', 'C4'], 49.6, 1.4, .13, .4, .2, 1700); sq(['A#2', 'F3', 'D4'], 51.06, .7, .13, .2, .1, 1700); sq(['C3', 'G3', 'A#3', 'F4'], 51.8, 1.3, .15, .2, .3, 1700); stru('Csus', 52.54, .26, False, .9, .03); [put(vibe(hz(x), 1.6, .10), 52.54 + .09 * j, 1.0, .3 - .1 * j) for j, x in enumerate(['G4', 'C5', 'F5'])]
q = .275; stl(T3, 53.20, q, .46); ukr(53.20, 54.30, ['F6', 'C7'], 8, .30, 'D.DUDUDU'); bs([(0, 'F2'), (1, 'A2'), (2, 'C2'), (3, 'E2')], 53.20, q, .40, .6); stru('F', 54.32, .40, False, 1.0, .018); put(pizz(hz('F2'), vel=.42, dur=.9), 54.32); cel([('C6', 0, .7), ('F6', 1, .8), ('A6', 2, .8), ('C7', 3, .9)], 54.34, .07, .17, .2); put(cymbal(.07, 1.0), 54.32)
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.0), (52.9, 1.0), (53.15, 1.25), (54.75, 1.25), (55.2, 0.0), (55.4, 0.0)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
OUT = [(-0.3, 2.25, 1), (4.15, 8.78, 1), (15.1, 17.3, 1), (21.75, 26.55, 1), (31.7, 38.6, 1), (39.85, 55.2, 1)]; bed(air(70, 650), OUT, 0.0052, -0.35); bed(air(90, 1400), OUT, 0.0038, 0.35)   # open sea air
INS = [(2.25, 4.15, 1), (8.78, 15.1, 1), (19.3, 21.75, 1), (26.55, 31.7, 1), (38.6, 39.85, 1)]; bed(air(60, 420), INS, 0.0050, 0.1); bed(room(DUR, 34)[:N], INS, 0.0034, -0.2)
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


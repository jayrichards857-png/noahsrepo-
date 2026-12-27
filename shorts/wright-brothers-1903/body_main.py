# ================= THE WRIGHT BROTHERS, 1903: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, in D major, for a small orchestra: piano, harp, strings, horns, a fiddle and a tin whistle. One tune runs through it, and
# its shape is the story: it steps up, falls back, and steps up higher. It starts as a scrap on one piano over a rough sea, is hummed by plucked
# strings in the bicycle shop, stops dead at the wing-warping box, climbs over the dunes, and only plays all the way through once the
# Flyer leaves the rail. The engine is a real part of the sound: it idles, takes the strain, and thins out as the machine climbs away.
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

def rumble(d, vel=1.0, seed=7, hi=170): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); g = np.clip(0.7 + 6 * filt(r.standard_normal(n), 1, 5), 0.25, 2.2); return vel * norm(filt(r.standard_normal(n), 28, hi) * g + 0.25 * filt(r.standard_normal(n), hi, 900) * g)
def whistle(d, vel=1.0, fs=(440, 554, 659, 830), seed=4): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); b = 1 - 0.05 * np.exp(-t * 16) - 0.05 * np.clip((t - d + 0.2) / 0.2, 0, 1); ph = 2 * np.pi * np.cumsum(b) / SR; return vel * norm(sum(np.sin(f * ph) + 0.3 * np.sin(2 * f * ph) for f in fs) + 0.8 * filt(r.standard_normal(n), 800, 6000)) * np.minimum(1, t / 0.05) * np.clip((d - t) / 0.12, 0, 1)
def fire(d, vel=1.0, seed=6): r = np.random.default_rng(seed); n = int(d * SR); g = np.clip(0.8 + 5 * filt(r.standard_normal(n), 2, 9), 0.3, 2); return vel * norm(filt(r.standard_normal(n), 60, 520) * g + 0.35 * filt(r.standard_normal(n), 520, 3500) * g + 0.5 * crackle(d, 1.0, 34, seed + 3)[:n])
def cheer(d, vel=1.0, seed=8): r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n); t = tt(n); [x.__iadd__(r.uniform(.4, 1) * filt(2 * ((np.cumsum(r.uniform(190, 460) * (1 + 0.12 * np.sin(2 * np.pi * r.uniform(.5, 1.6) * t + r.uniform(0, 6)))) / SR) % 1) - 1, 500, 2700, 2) * np.clip(np.sin(2 * np.pi * r.uniform(.4, .9) * t + r.uniform(0, 6)) + .5, 0, 1)) for _ in range(16)]; return vel * norm(norm(x) + 0.35 * norm(filt(r.standard_normal(n), 700, 4000)))
def pbell(f, d=4.5, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * m * t + k) * np.exp(-t * q) for k, (m, a, q) in enumerate([(0.5, .55, .6), (1, 1, .8), (1.189, .6, 1.2), (1.5, .35, 1.6), (2, .7, 1.7), (2.52, .25, 2.6), (3.01, .25, 3.2), (4.1, .18, 5)]))) * np.minimum(1, t / 0.003)
def hoof(vel=1.0, seed=1, f=210): r = np.random.default_rng(seed); n = int(0.13 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * r.uniform(.9, 1.1) * t) * np.exp(-t * 55) + 0.5 * filt(r.standard_normal(n), 200, 1700) * np.exp(-t * 60)) * np.minimum(1, t / 0.0015)
def trot(t0, t1, vol, pan=0.0, dt=0.17, seed=0): [fx.add(hoof(1.0, seed + j), t0 + j * dt + 0.02 * hsh(j, seed), vol * (0.7 + 0.5 * hsh(j, seed + 1)), pan) for j in range(int((t1 - t0) / dt))]
def field(vel=1.0, seed=1):   # the deep side drum of a marching company
    r = np.random.default_rng(seed); n = int(0.45 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(98 * (1 + 0.6 * np.exp(-t * 40))) / SR) * np.exp(-t * 11) + 0.5 * filt(r.standard_normal(n), 500, 4200) * np.exp(-t * 26)) * np.minimum(1, t / 0.0015)
B = 0.6
def stomp(t0, t1, vol, k=5, div=1, seed=0, pan=0.5):   # many feet landing near the beat, never quite together
    j = int(np.ceil(t0 / (B / div) - 1e-6))
    while j * B / div < t1:
        for q in range(k): a = j * B / div + 0.075 * (hsh(j * 7 + q, seed) - .3); fx.add(boot(1.0, 300 + (j * 5 + q) % 40), max(0, a), vol * (0.45 + 0.75 * hsh(j + 3 * q, seed + 1)) * (1 if j % div == 0 else .55), pan * (2 * hsh(j + q, seed + 2) - 1))
        j += 1
def steps1(ts, vol, pan=0.0, seed=0): [fx.add(boot(1.0, 340 + seed + j % 9), a, vol * (.8 + .4 * hsh(j, seed)), pan) for j, a in enumerate(ts)]
def rainf(d, vel=1.0, seed=4): r = np.random.default_rng(seed); n = int(d * SR); x = 0.8 * filt(r.standard_normal(n), 900, 7500) + 0.3 * filt(r.standard_normal(n), 200, 900); m = 700; [x.__setitem__(slice(i, i + m), x[i:i + m] + r.uniform(1, 4) * filt(r.standard_normal(m), 700, 5200) * np.exp(-tt(m) * 420)) for i in r.integers(0, n - m, int(70 * d))]; return vel * norm(x)
def clatter(vel=1.0, d=0.5, rate=23, seed=3): n = int(d * SR); x = np.zeros(n + 2000); [x.__setitem__(slice(int(j / rate * SR), int(j / rate * SR) + 900), x[int(j / rate * SR):int(j / rate * SR) + 900] + (.4 + .6 * hsh(j, seed)) * woodblock(1.0, 1150 + 260 * np.sin(j * .5))[:900]) for j in range(int(d * rate))]; return vel * norm(x)   # a stork clapping its bill
def hammer(vel=1.0, seed=1): r = np.random.default_rng(seed); n = int(0.22 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 310 * r.uniform(.94, 1.06) * t) * np.exp(-t * 38) + 0.7 * np.sin(2 * np.pi * 165 * t) * np.exp(-t * 30) + 0.8 * filt(r.standard_normal(n), 900, 6000) * np.exp(-t * 130) + 0.25 * np.sin(2 * np.pi * 2350 * t) * np.exp(-t * 45))
def moan(d, vel=1.0, seed=2): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); f = r.uniform(120, 230) * (1 + 0.10 * np.sin(np.pi * t / d) - 0.12 * t / d + 0.01 * np.sin(2 * np.pi * 5 * t)); s = 2 * ((np.cumsum(f) / SR) % 1) - 1; return vel * norm(filt(s, 220, 780, 2) + 0.15 * filt(r.standard_normal(n), 500, 2600)) * np.sin(np.pi * t / d) ** 1.4
def handbell(vel=1.0, f=1480, d=1.3): return vel * norm(pbell(f, d, 1.0) + 0.3 * pbell(f * 2.76, d, 1.0))
def motor(d, rate=30, vel=1.0, seed=5, lo=70, hi=1500, rough=0.10):   # four cylinders, no silencer: a train of soft bangs, never quite even
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n + 6000); at = 0.0; j = 0
    b = [norm(filt(r.standard_normal(2600), lo, hi) * np.exp(-tt(2600) * 95)) + 0.9 * np.sin(2 * np.pi * (74 + 5 * k) * tt(2600)) * np.exp(-tt(2600) * 60) for k in range(4)]
    f = rate if callable(rate) else (lambda a: rate)
    while at < d: i = int(at * SR); x[i:i + 2600] += b[j % 4] * (1, .82, .93, .78)[j % 4] * r.uniform(.8, 1.1); at += (1 + r.normal(0, rough * .4)) / f(at); j += 1
    return vel * norm(np.tanh(1.3 * x[:n]))
def props(d, rate=11.6, vel=1.0, seed=7): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 130, 1100) * (0.35 + 0.65 * np.sin(np.pi * rate * t) ** 4))   # two blades cutting the air
def chain(d, rate=26, vel=1.0, seed=9):   # bicycle chain over sprockets
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n + 900); [x.__setitem__(slice(i, i + 700), x[i:i + 700] + r.uniform(.5, 1) * filt(r.standard_normal(700), 2200, 7800) * np.exp(-tt(700) * 420)) for i in (np.arange(0, d - .03, 1 / rate) * SR).astype(int)]; return vel * norm(x[:n])
def spokes(d, f0=22, f1=14, vel=1.0): n = int(d * SR); t = tt(n); ph = np.cumsum(np.linspace(f0, f1, n)) / SR; return vel * norm(filt(np.random.default_rng(3).standard_normal(n), 1400, 6000) * np.exp(-((ph % 1) * 11)) )
def bikebell(vel=1.0, d=0.9): n = int(d * SR); t = tt(n); k = np.zeros(n); [k.__iadd__(np.where(t >= a, np.exp(-np.clip(t - a, 0, 9) * 9), 0) * g) for a, g in ((0, 1), (.065, .8), (.13, .9), (.195, .7), (.26, .8))]; return vel * norm((np.sin(2 * np.pi * 2210 * t) + .6 * np.sin(2 * np.pi * 3480 * t) + .4 * np.sin(2 * np.pi * 5120 * t)) * k)
def steamhorn(d=1.6, vel=1.0, f=116): n = int(d * SR); t = tt(n); return vel * norm(sum(np.sin(2 * np.pi * f * h * t * (1 + .0008 * np.sin(5 * t))) / h ** .8 for h in (1, 1.5, 2, 3, 4, 5)) + .15 * filt(np.random.default_rng(6).standard_normal(n), 150, 1200)) * np.minimum(1, t / .14) * np.clip((d - t) / .35, 0, 1)
def puff(vel=1.0, seed=1): r = np.random.default_rng(seed); n = int(0.17 * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 160, 2400)) * np.minimum(1, t / .012) * np.exp(-t * 22)
def canvas(d, vel=1.0, seed=4): r = np.random.default_rng(seed); n = int(d * SR); return vel * norm(filt(r.standard_normal(n), 220, 2800) * np.clip(filt(r.standard_normal(n), 5, 16) * 9, 0, 2.4))   # muslin rippling
def sand(vel=1.0, seed=1): r = np.random.default_rng(seed); n = int(0.2 * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 700, 5200)) * np.minimum(1, t / .03) * np.exp(-t * 19)
def sandrun(t0, t1, dt, vol, pan=0.0, seed=0): [fx.add(sand(1.0, seed + j), t0 + j * dt, vol * (.75 + .5 * hsh(j, seed)), pan + .1 * (-1) ** j) for j in range(int((t1 - t0) / dt))]
def fan(d, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm(filt(np.random.default_rng(8).standard_normal(n), 160, 1500) * (.7 + .3 * np.sin(2 * np.pi * 27 * t)) + .25 * np.sin(2 * np.pi * 81 * t))
def bark(vel=1.0): n = int(.16 * SR); t = tt(n); f = 430 + 260 * np.exp(-((t - .03) / .03) ** 2); s = 2 * ((np.cumsum(f) / SR) % 1) - 1; return vel * norm(filt(s, 500, 2300, 2)) * np.minimum(1, t / .008) * np.exp(-t * 20)
W0 = lambda d, seed=21, f=520: fade(wind(d, 1.0, seed, f), 0.12, 0.15)
# 1. a liner's bow in heavy weather
fx.add(fade(waves(2.7, 1.0, 1.25, 8, 3200), 0.02, 0.2), 0.0, 0.115); fx.add(fade(rumble(2.6, 1.0, 3, 190), 0.02, 0.2), 0.0, 0.085); fx.add(W0(2.6, 21, 620), 0.0, 0.055, -0.3); fx.add(steamhorn(1.5), 0.10, 0.052, 0.35); fx.add(creak(0.5, 1.0, 150, 30), 0.9, 0.030, -0.3); fx.add(shaped(whoosh(0.9, 1.0), [(0, .1), (.35, 1), (.9, 0)]), 1.25, 0.050); [fx.add(gull(1.0, 0.4), a, 0.010, p) for a, p in ((0.55, .6), (1.9, -.5))]
# 2. the globe turns; a clock counts the weeks
fx.add(shaped(whoosh(0.8, 1.0), [(0, .2), (.4, 1), (.8, 0)]), 2.35, 0.045); [fx.add(tap(1.0) if j % 2 else click(1.0, 0.014, 900, 5200), 2.62 + 0.25 * j, 0.016, 0.25) for j in range(8)]; fx.add(fade(waves(1.0, 1.0, 1.0, 11, 2400), 0.2, 0.3), 2.6, 0.026, -0.3); [fx.add(puff(1.0, 40 + j), 3.42 + 0.115 * j, 0.022, -0.2 + 0.08 * j) for j in range(5)]; fx.add(steamhorn(0.55, 1.0, 330), 3.45, 0.010, 0.1); fx.add(fade(paper(1.0, 0.4), 0.02, 0.2), 4.4, 0.020)
# 3. two brothers, one hill, no brakes
fx.add(shaped(spokes(2.75, 15, 27), [(0, .3), (1.4, 1), (2.7, .7)]), 4.88, 0.046, -0.15); fx.add(shaped(chain(2.7, 21), [(0, .4), (1.4, 1), (2.7, .5)]), 4.9, 0.014, 0.2); fx.add(fade(wheels(2.7, 1.0, 83), 0.1, 0.15), 4.88, 0.036); fx.add(bikebell(1.0), 5.12, 0.024, 0.3); fx.add(bikebell(1.0, 0.7), 6.62, 0.018, -0.4); fx.add(shaped(whoosh(1.0, 1.0), [(0, .1), (.6, 1), (1, 0)]), 6.75, 0.050); [fx.add(lark(1.0, 0.8, 87 + j), a, 0.008, p) for j, (a, p) in enumerate(((5.5, .5), (6.3, -.5)))]
# 4. West Third Street, Dayton
trot(7.7, 10.25, 0.022, 0.35, 0.21, 82); fx.add(fade(wheels(2.6, 1.0, 84), 0.15, 0.2), 7.7, 0.020, 0.3); fx.add(fade(murmur(2.6, 1.0, 5, 8), 0.15, 0.2), 7.7, 0.022); [fx.add(handbell(1.0, 1180, 0.7), a, 0.012, -0.5) for a in (8.02, 8.24)]; fx.add(bikebell(1.0, 0.6), 9.7, 0.010, 0.6)
# 5. the workbench: a wheel is trued, a file, a tap
fx.add(fade(spokes(1.65, 9, 7), 0.03, 0.1), 10.36, 0.040, -0.1); [fx.add(tap(1.0), a, 0.040, 0.3) for a in (10.62, 10.86, 11.62)]; [fx.add(shaped(scrape(0.26, 1.0, 14 + j), [(0, 0), (.1, 1), (.26, 0)]), 11.0 + 0.27 * j, 0.012, 0.4) for j in range(2)]; fx.add(clink(1.0, 41), 11.42, 0.016, -0.3)
# 6. the box: twist, and twist back
fx.add(fade(crackle(3.0, 1.0, 5, 36), 0.2, 0.2), 12.05, 0.007, -0.5); fx.add(paper(1.0, 0.3), 12.12, 0.030); fx.add(shaped(creak(0.5, 1.0, 420, 32), [(0, 0), (.25, 1), (.5, 0)]), 12.32, 0.050, -0.1); fx.add(paper(1.0, 0.25), 12.42, 0.032, -0.1); fx.add(shaped(creak(0.55, 1.0, 380, 33), [(0, 0), (.25, 1), (.55, 0)]), 12.97, 0.055, 0.1); fx.add(paper(1.0, 0.25), 13.08, 0.034, 0.1); fx.add(shaped(whoosh(0.9, 1.0), [(0, .1), (.55, 1), (.9, 0)]), 13.55, 0.018); fx.add(silk(0.4, 1.0, 62), 14.2, 0.018)
# 7-8. birds, then a glider that borrowed from them
fx.add(W0(1.95, 22, 560), 15.05, 0.050); [fx.add(gull(1.0, 0.42), a, g, p) for a, g, p in ((15.25, .020, -.4), (15.9, .024, .3), (16.45, .016, .6))]; [fx.add(flap(0.3, 1.0, 11), a, 0.024, p) for a, p in ((15.4, .2), (15.85, -.2), (16.3, .1), (16.7, -.1))]
fx.add(shaped(whoosh(1.15, 1.0), [(0, .2), (.5, 1), (1.15, 0)]), 16.92, 0.060, 0.1); fx.add(fade(canvas(1.1), 0.05, 0.12), 16.95, 0.052); fx.add(creak(0.35, 1.0, 260, 34), 17.2, 0.026, 0.2); sandrun(16.98, 17.5, 0.15, 0.026, -0.4, 3)
# 9. the wind tunnel: a fan, a balance, a pencil
fx.add(shaped(fan(2.15), [(0, 0), (.25, 1), (1.9, 1), (2.15, 0)]), 17.98, 0.052, -0.2); [fx.add(ping(1900 + 130 * j, 0.3, 1.0, 0.1), 18.3 + 0.42 * j, 0.007, 0.3) for j in range(4)]; fx.add(pen(0.7, 1.0, 5), 19.15, 0.030, 0.35); fx.add(shaped(creak(0.4, 1.0, 520, 35), [(0, 0), (.2, 1), (.4, 0)]), 18.9, 0.012)
# 10. the dunes, December
fx.add(W0(2.4, 23, 480), 20.05, 0.075, -0.2); [fx.add(gull(1.0, 0.4), a, 0.014, p) for a, p in ((20.5, .6), (21.95, -.5))]; fx.add(fade(canvas(2.2, 1.0, 6), 0.2, 0.2), 20.1, 0.018, -0.5); fx.add(fade(waves(2.3, 1.0, 1.9, 9, 1800), 0.2, 0.2), 20.1, 0.020, 0.6)
# 11. the map
fx.add(fade(paper(1.0, 0.45), 0.02, 0.15), 22.38, 0.055); [fx.add(puff(1.0, 60 + j), 22.62 + 0.118 * j, 0.034 * (1.1 - .03 * j), -0.35 + 0.05 * j) for j in range(10)]; fx.add(steamhorn(0.5, 1.0, 349), 22.72, 0.012, -0.3); fx.add(thud(1.0, 23, 210), 24.03, 0.070, 0.2); fx.add(tap(1.0), 24.03, 0.032, 0.2)
# 12. out onto the sand
fx.add(W0(3.7, 24, 500), 24.5, 0.070, 0.2); sandrun(24.6, 26.2, 0.27, 0.036, -0.2, 11); sandrun(24.7, 26.2, 0.29, 0.030, 0.3, 31); fx.add(creak(0.4, 1.0, 180, 36), 25.0, 0.024); fx.add(creak(0.4, 1.0, 210, 37), 25.75, 0.020, 0.3); [fx.add(bark(1.0), a, 0.018, 0.1) for a in (25.42, 25.62)]
# 13. the handshake; the engine catches
fx.add(silk(0.3, 1.0, 66), 26.72, 0.026); fx.add(clink(1.0, 45), 27.06, 0.014); fx.add(shaped(motor(1.15, lambda a: 9 + 21 * min(1, a / .8), 1.0, 5), [(0, .55), (.5, .9), (1.15, 1)]), 27.10, 0.074, -0.1); fx.add(shaped(props(1.15, 9), [(0, .1), (1.15, 1)]), 27.10, 0.040); fx.add(shaped(chain(1.1, 24), [(0, .2), (1.1, 1)]), 27.14, 0.012, 0.3)
# 14. flat on the wing: the rail rumbles, and then it does not
fx.add(shaped(motor(1.95, 31, 1.0, 6), [(0, 1), (1.0, 1), (1.5, .72), (1.95, .72)]), 28.18, 0.078, 0.2); fx.add(shaped(props(1.95, 11.6), [(0, .8), (1.95, 1)]), 28.18, 0.042, -0.1); fx.add(shaped(rumble(1.0, 1.0, 9, 210), [(0, .5), (.7, 1), (.84, 1), (.9, 0), (1.0, 0)]), 28.18, 0.090); fx.add(shaped(chain(0.85, 30), [(0, .6), (.8, 1), (.85, 0)]), 28.2, 0.018); [fx.add(tap(1.0), 28.22 + d, 0.026, 0.2 * (-1) ** j) for j, d in enumerate((0, .2, .36, .49, .6, .7, .79))]; fx.add(shaped(wind(1.3, 1.0, 25, 700), [(0, 0), (.35, 1), (1.3, .7)]), 28.95, 0.058)
# 15-16. it goes past; a boy's cheer; and one photograph
fx.add(shaped(motor(1.62, 30, 1.0, 7), [(0, .7), (.7, 1), (1.62, .7)]), 30.08, 0.068, 0.1); fx.add(shaped(props(1.6, 11.6, 1.0, 8), [(0, .7), (.7, 1), (1.6, .7)]), 30.08, 0.038, -0.1); fx.add(shaped(cheer(1.6, 1.0, 8), [(0, 0), (.4, 1), (1.6, .7)]), 30.1, 0.034, -0.4); sandrun(30.12, 31.6, 0.17, 0.030, -0.5, 41)
fx.add(shaped(motor(0.62, 29, 1.0, 8), [(0, .7), (.62, .6)]), 31.65, 0.070, -0.3); fx.add(shaped(props(0.62, 11.6), [(0, 1), (.62, 1)]), 31.65, 0.036, -0.3); fx.add(shutter(1.0), 32.24, 0.160, 0.1); fx.add(click(1.0, 0.02, 700, 5000), 32.25, 0.085, 0.1); fx.add(fade(paper(1.0, 0.35), 0.02, 0.2), 32.62, 0.030)
# 17. a tape along the sand
fx.add(W0(3.3, 26, 460), 33.0, 0.052, 0.3); fx.add(shaped(chain(0.95, 38, 1.0, 12), [(0, .5), (.7, 1), (.95, 0)]), 33.1, 0.022, 0.1); fx.add(shaped(silk(0.9, 1.0, 68), [(0, .4), (.7, 1), (.9, 0)]), 33.1, 0.030); fx.add(tap(1.0), 34.03, 0.060); fx.add(sand(1.0, 71), 34.3, 0.034, -0.2); fx.add(sand(1.0, 72), 34.65, 0.034, 0.2); fx.add(gull(1.0, 0.4), 34.2, 0.012, 0.6); sandrun(35.0, 36.2, 0.3, 0.020, 0.5, 51)
# 19-21. three more
for a, d, v, p, s in ((36.35, 0.98, .068, -.4, 11), (37.3, 0.98, .070, .4, 12), (38.25, 0.78, .078, 0.0, 13)): fx.add(shaped(motor(d, 30 + s % 3, 1.0, s), [(0, .5), (d * .5, 1), (d, .6)]), a, v, p); fx.add(shaped(props(d, 11.6, 1.0, s), [(0, .5), (d * .5, 1), (d, .6)]), a, v * .55, -p); fx.add(shaped(whoosh(d, 1.0), [(0, .1), (d * .5, 1), (d, 0)]), a, 0.034, p)
fx.add(shaped(cheer(1.9, 1.0, 9), [(0, .3), (1.0, 1), (1.9, 0)]), 37.35, 0.046)
# 22. fifty-nine seconds
fx.add(shaped(motor(2.4, 30, 1.0, 14), [(0, .9), (1.4, .7), (2.4, .25)]), 39.0, 0.056, -0.1); fx.add(shaped(props(2.4, 11.6, 1.0, 15), [(0, 1), (1.4, .7), (2.4, .25)]), 39.0, 0.044, 0.1); fx.add(W0(2.5, 27, 640), 39.0, 0.060); fx.add(fade(waves(2.4, 1.0, 1.8, 10, 1900), 0.2, 0.4), 39.0, 0.026, 0.5); fx.add(gull(1.0, 0.4), 39.9, 0.012, -0.5)
# 23. the years go by, louder and then smoother
fx.add(shaped(wind(3.6, 1.0, 28, 600), [(0, .4), (1.5, 1), (3.6, .7)]), 41.25, 0.050); fx.add(shaped(motor(1.0, 44, 1.0, 16, 80, 1100, .05), [(0, .3), (.4, 1), (1.0, 0)]), 41.55, 0.042, -0.4); fx.add(shaped(motor(1.1, 58, 1.0, 17, 80, 1000, .04), [(0, 0), (.45, 1), (1.1, 0)]), 42.05, 0.046, 0.3); fx.add(shaped(motor(1.2, 74, 1.0, 18, 70, 900, .03), [(0, 0), (.5, 1), (1.2, 0)]), 42.6, 0.050, -0.2); fx.add(jet(1.9, [(0, 0), (.9, .8), (1.9, .3)], [(0, 900), (1.9, 1200)]), 43.1, 0.060, 0.1)
# 24. the apron
fx.add(jet(2.0, [(0, .5), (.8, .8), (2.0, 0)], [(0, 1300), (2.0, 900)]), 44.7, 0.050, 0.4); fx.add(fade(murmur(1.9, 1.0, 94, 13), 0.15, 0.2), 44.72, 0.034); [fx.add(ping(f, 0.7, 1.0, 0.2), a, 0.010, -0.3) for f, a in ((1047, 45.0), (1319, 45.16))]; [fx.add(soft(1.0, 20 + j), 44.85 + 0.26 * j, 0.020, 0.3 * (-1) ** j) for j in range(6)]
# 25. the same hill, now
fx.add(W0(4.6, 29, 420), 46.45, 0.034, -0.2); [fx.add(lark(1.0, 0.9, 97 + j), a, 0.010, p) for j, (a, p) in enumerate(((46.8, .5), (48.0, -.5), (50.1, .4)))]; fx.add(jet(3.6, [(0, 0), (1.9, 1.0), (3.1, .5), (3.6, 0)], [(0, 1200), (1.9, 1050), (3.6, 640)]), 47.7, 0.058, 0.0); fx.add(silk(0.4, 1.0, 104), 48.6, 0.018); fx.add(fade(murmur(4.0, 1.0, 98, 6), 0.4, 0.5), 46.7, 0.012, 0.4)
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.0), (51.22, 1.0), (51.42, 0.0), (51.6, 0.0)]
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
def ff(seq, t0, vel=0.10, bt=0.36, pan=0.2):   # a wooden fife, an octave above where it is written
    for q, b, d in seq: put(recorder(hz(q) * 2, d * bt * 0.94, vel), t0 + b * bt, 1.0, pan)
def drums(t0, t1, dt, vel=0.2, pat=(1, 0, .45, .45, .8, 0, .5, .3)):   # the company's drum: long roll figures on the snare, the deep drum on one
    j = 0
    while t0 + j * dt < t1 - 0.02:
        g = pat[j % len(pat)]
        if g: put(tabor(vel * g, True, 300 + j), t0 + j * dt, 1.0, 0.25)
        if j % 8 == 0: put(field(vel * 1.25), t0 + j * dt, 1.0, -0.1)
        j += 1
def hrp(seq, t0, dt, vel=0.19, dur=1.5): [put(harp(hz(q), dur, vel), t0 + dt * j, 1.0, -0.45 + 0.9 * j / max(1, len(seq) - 1)) for j, q in enumerate(seq)]
RISE = [('D4', 0, .9), ('G4', 1, .9), ('A4', 2, .5), ('B4', 2.5, .5), ('D5', 3, 1.4), ('E5', 4.5, .5), ('D5', 5, .9), ('B4', 6, 1.6)]
def shawm(f, dur, vel=0.2):   # a loud double reed: narrow pulse through a nasal formant
    n = int(dur * SR); t = tt(n); v = 1 + 0.006 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - .12) / .15, 0, 1) - 0.03 * np.exp(-t * 42); ph = np.cumsum(f * v) / SR; x = ((ph % 1) < .20) - .20; x = filt(x.astype(float), 650, 3300, 2) + 0.7 * filt(x.astype(float), 1050, 1600, 2) + 0.35 * filt(x.astype(float), 150, 900, 2)
    return vel * norm(x) * np.minimum(1, t / 0.018) * np.clip((dur - t) / 0.04, 0, 1)
def gurdy(notes, dur, vel=0.2, buzz=0.48, k=0.5):   # hurdy-gurdy drones; the buzzing bridge speaks on the beat
    n = int(dur * SR); t = tt(n); x = np.zeros(n); r = np.random.default_rng(4)
    for i, q in enumerate(notes): f = hz(q); x += filt(2 * ((np.cumsum(f * (1 + 0.0025 * np.sin(2 * np.pi * (1.9 + .3 * i) * t + i))) / SR) % 1) - 1, 90, 2600, 2) * (1 if i == 0 else .7)
    b = np.exp(-((t % buzz) * 11)) + 0.6 * np.exp(-(((t - buzz * .5) % buzz) * 16)); x = norm(x) * (0.72 + 0.12 * np.sin(2 * np.pi * 3.1 * t)) + k * norm(filt(x * (1 + .4 * r.standard_normal(n)), 1500, 5200, 2)) * b
    return vel * norm(x) * np.minimum(1, t / 0.05) * np.clip((dur - t) / 0.08, 0, 1)
def pipe(f, dur, vel=0.12): return recorder(f, dur, vel)
def tune(fn, seq, t0, vel, bt=B, pan=0.0, tr=1.0, leg=0.92):
    for q, b, d in seq: put(fn(hz(q) * tr, d * bt * leg, vel), t0 + b * bt, 1.0, pan)
def beat(t0, t1, vel=0.2, pat=(1, 0, .4, .5), seed=0):   # tabor: the pattern runs in eighths from a beat of the grid
    j = 0
    while t0 + j * B / 2 < t1 - 0.02:
        g = pat[j % len(pat)]
        if g: put(tabor(vel * g, j % 4 == 2, seed + j), t0 + j * B / 2, 1.0, 0.12)
        j += 1
def deep(ts, vel): [put(field(vel), a) for a in ts]
def cut(seq, a, b): return [(q, s - a, min(d, b - s)) for q, s, d in seq if a <= s < b]
# ---- the tune: up a step, up a leap, fall back; then higher. In quarter notes, D major
TH = [('A3', 0, 1), ('D4', 1, 1), ('E4', 2, 1), ('A4', 3, 2), ('F#4', 5, .5), ('G4', 5.5, .5), ('E4', 6, 2), ('A3', 8, 1), ('E4', 9, 1), ('F#4', 10, 1), ('B4', 11, 1.5), ('A4', 12.5, .5), ('D5', 13, 3)]
up = lambda seq, o=1: [(q[:-1] + str(int(q[-1]) + o), b, d) for q, b, d in seq]
wh = lambda f, d, v=0.1: recorder(f, d, v)
fid = lambda f, d, v=0.1: fiddle(f, d, v, 0.6, 3200)
def vln(f, d, v=0.2): return strings([f, f * 1.0], d + 0.12, v, 0.05, 0.16, 4600)
def sq(ch, t0, d, v=0.2, a=0.1, r=0.3, b=1800): st(ch, t0, d, v, a, r, b)
def arp(chs, t0, step, vel=0.2, fn=pizz, pan=0.25):   # broken chords: one list of notes per chord
    j = 0
    for c in chs:
        for q in c: put(fn(hz(q), vel=vel * (1.15 if j % 4 == 0 else .85)), t0 + j * step, 1.0, pan * (-1) ** j); j += 1
# 1. the crossing: low, rough, in the wrong key; the tune tries its first three notes
put(boom(2.6, 0.55, 54, 29), 0.0); sq(['B1', 'F#2', 'B2', 'D3'], 0.0, 2.4, 0.42, 0.03, 0.2, 1500); ost(0.0, 2.45, ['B2', 'B2', 'G2', 'F#2'], 0.15, 0.30, 0.5, (0, 0, 7, 0, 3, 0, 7, 0), 1500); put(brass(['B2', 'F#3', 'D4'], 1.1, 0.36, 0.04, 0.3, 2200), 0.02); put(brass(['G2', 'D3', 'B3', 'E4'], 0.9, 0.34, 0.05, 0.25, 2300), 1.28); [put(timp(hz(q), 0.42), a) for q, a in (('B2', 0.0), ('F#2', .6), ('G2', 1.2), ('F#2', 1.8), ('F#2', 2.1), ('F#2', 2.25))]; put(swell_cym(0.7, 0.16), 1.85)
# 2. the globe: a clock in the harp, long way round
hrp(['F#3', 'B3', 'D4', 'F#4', 'B4', 'D5'], 2.5, 0.05, 0.16); [put(pizz(hz(q), 0.28), 2.75 + 0.25 * j, 1.0, 0.2 * (-1) ** j) for j, q in enumerate(['B3', 'F#3', 'A3', 'F#3', 'G3', 'D3', 'G3', 'A3'])]; sq(['G2', 'D3', 'B3', 'F#4'], 2.5, 1.2, 0.20, 0.25, 0.3, 1500); sq(['A2', 'E3', 'G3', 'C#4'], 3.75, 1.05, 0.22, 0.2, 0.1, 1700); put(swell_cym(0.8, 0.12), 4.05); cel([('F#5', 0, .7), ('E5', 1, .6), ('D5', 2, .6)], 3.0, 0.13, 0.5)
# 3. two brothers: the sun comes out, a jig on a whistle
JIG = [('D5', 0, .5), ('E5', .5, .5), ('A5', 1, 1), ('F#5', 2, .5), ('G5', 2.5, .5), ('E5', 3, 1), ('A4', 4, .5), ('E5', 4.5, .5), ('F#5', 5, .5), ('B5', 5.5, .75), ('A5', 6.25, .25), ('D6', 6.5, 1.2)]
Q = 0.36; tune(wh, JIG, 4.92, 0.10, Q, 0.25); tune(fid, up(JIG, -1), 4.92, 0.10, Q, -0.25); arp([['D3', 'A3', 'F#3', 'A3'], ['A2', 'E3', 'C#3', 'E3'], ['B2', 'F#3', 'D3', 'F#3'], ['G2', 'D3', 'B2', 'D3']], 4.92, Q / 2, 0.36); sq(['D3', 'F#3', 'A3'], 4.9, 1.3, 0.20, 0.06, 0.2, 2200); sq(['G2', 'D3', 'B3'], 6.3, 1.2, 0.22, 0.06, 0.2, 2200); put(boom(1.4, 0.30, 58, 34), 4.92); put(cymbal(0.09, 1.6), 4.92); beat(4.92, 7.5, 0.15)
# 4-5. Dayton, and the bench: plucked, tidy, busy
arp([['D3', 'F#3', 'A3', 'D4'], ['B2', 'D3', 'F#3', 'B3'], ['G2', 'B2', 'D3', 'G3'], ['A2', 'C#3', 'E3', 'A3']], 7.68, 0.165, 0.30); tune(lambda f, d, v: bassoon(f, d, v), [('D3', 0, .9), ('A2', 1, .9), ('B2', 2, .9), ('F#2', 3, .9), ('G2', 4, .9), ('D2', 5, .9), ('A2', 6, 1.6)], 7.68, 0.16, 0.33, -0.2); tune(wh, [('F#5', 0, 1.5), ('A5', 1.5, .5), ('G5', 2, 1), ('E5', 3, 1), ('F#5', 4, 2)], 8.34, 0.050, 0.33, 0.3)
arp([['B2', 'F#3', 'B3', 'F#3'], ['E3', 'B3', 'G3', 'B3'], ['A2', 'G3', 'C#4', 'E4']], 10.38, 0.135, 0.30); [put(woodblock(0.10, 1500 - 200 * (j % 2)), 10.38 + 0.27 * j, 1.0, 0.3) for j in range(6)]; sq(['B2', 'F#3', 'D4'], 10.36, 0.7, 0.14, 0.1, 0.2, 1500); sq(['A2', 'E3', 'G3'], 11.1, 0.8, 0.15, 0.1, 0.12, 1500); cel([('B4', 0, .8), ('C#5', 1, .8), ('E5', 2, .9)], 11.0, 0.13, 0.27)
# 6. the box: everything stops; an idea in five notes
put(pad(['G2', 'D3', 'A3', 'B3'], 3.0, 0.22, 0.5, 0.4), 12.0); cel([('A4', 0, .9), ('D5', 1, .9), ('E5', 2, .9), ('A5', 3, 1.0), ('F#5', 5, .8), ('G5', 5.5, .7), ('E5', 6, .8)], 12.3, 0.24, 0.36); pn([('D3', 0, .7), ('A3', 1, .6), ('E4', 2, .6), ('F#4', 3, .7), ('C#3', 5, .6), ('A3', 6, .6)], 12.3, 0.24, 0.36, -0.1); put(tremolo(['A4', 'D5'], 1.7, 0.08, 9, 3600, 1.2, 0.05), 13.4); put(swell_cym(1.0, 0.12), 14.12); sq(['A2', 'E3', 'C#4', 'G4'], 14.2, 0.85, 0.20, 0.4, 0.06, 1900)
# 7-8. over the dunes: the first half of the tune, on the horn, with wings under it
arp([['D3', 'A3', 'D4', 'F#4', 'A4', 'F#4', 'D4', 'A3'], ['B2', 'F#3', 'B3', 'D4', 'F#4', 'D4', 'B3', 'F#3'], ['G2', 'D3', 'G3', 'B3', 'D4', 'B3']], 15.1, 0.13, 0.20, harp, 0.3); tune(horn, cut(TH, 0, 8), 15.1, 0.40, 0.36, -0.1); sq(['D2', 'A2', 'F#3', 'A3'], 15.08, 0.95, 0.26, 0.1, 0.25, 1900); sq(['B1', 'F#2', 'D3', 'A3'], 16.05, 0.9, 0.26, 0.1, 0.2, 1900); sq(['G2', 'D3', 'B3', 'D4'], 16.95, 1.0, 0.30, 0.05, 0.2, 2400); put(cymbal(0.09, 1.6), 16.95)
# 9. two hundred little wings: patience, in sixteenths
arp([['E3', 'B3', 'E4', 'B3'], ['F#3', 'B3', 'E4', 'B3'], ['G3', 'B3', 'E4', 'B3'], ['A3', 'C#4', 'E4', 'C#4']], 18.0, 0.13, 0.26); [put(woodblock(0.07, 1700), 18.0 + 0.26 * j, 1.0, 0.3) for j in range(8)]; sq(['E2', 'B2', 'G3'], 18.0, 1.1, 0.18, 0.15, 0.2, 1400); sq(['A2', 'E3', 'C#4'], 19.05, 1.0, 0.22, 0.15, 0.1, 1700); tune(wh, [('B4', 0, 1), ('E5', 1, 1), ('F#5', 2, 1), ('G5', 3, 1), ('A5', 4, 2.6)], 18.26, 0.050, 0.26, 0.3); put(swell_cym(0.7, 0.10), 19.45)
# 10. December 17: the date, plainly
put(boom(2.4, 0.34, 52, 30), 20.12); sq(['D2', 'A2', 'D3', 'E3'], 20.1, 1.15, 0.24, 0.12, 0.3, 1300); sq(['B1', 'F#2', 'D3', 'A3'], 21.25, 1.15, 0.24, 0.15, 0.2, 1300); pn([('D4', 0, .7), ('E4', 1, .7), ('A4', 2, .9), ('F#4', 4, .7), ('E4', 5, .6)], 20.2, 0.30, 0.36, 0.1); put(tremolo(['A4', 'E5'], 2.0, 0.05, 8, 5200, 0.8, 0.3), 20.3)
# 11. the train south: a side drum for wheels
ost(22.44, 24.0, ['G2', 'A2', 'B2'], 0.13, 0.27, 0.3, (0, 7, 12, 7), 1700); [put(tabor(0.10 * (1.4 if j % 4 == 0 else .8), j % 2 == 1, j), 22.44 + 0.13 * j, 1.0, 0.2) for j in range(12)]; tune(horn, [('G3', 0, 1), ('D4', 1, 1), ('E4', 2, 1), ('A4', 3, 1.4)], 22.5, 0.28, 0.38, -0.2); put(timp(hz('D3') / 2, 0.36), 24.03); sq(['D3', 'A3', 'E4'], 24.03, 0.55, 0.22, 0.04, 0.2, 2000)
# 12-13. carrying it out; two brothers shake hands; the wait
ost(24.6, 27.1, ['D2', 'D2', 'B1', 'G1', 'A1'], 0.30, 0.24, 0.4, (0, 12, 7, 12), 1200); sq(['D3', 'A3', 'D4'], 24.55, 1.2, 0.18, 0.2, 0.25, 1500); sq(['G2', 'D3', 'B3'], 25.75, 1.35, 0.20, 0.2, 0.15, 1600); tune(horn, [('D4', 0, 1), ('E4', 1, 1), ('A4', 2, 2)], 24.7, 0.24, 0.42, -0.2); pn([('A4', 0, .7), ('G4', 1, .6), ('F#4', 2, .7), ('E4', 3, .6)], 26.3, 0.25, 0.3, 0.15)
A8 = 0.15; ost(27.1, 28.92, ['A1', 'A1', 'A1', 'A1'], A8, 0.34, 0.9, (0, 12, 12, 0, 12, 0, 12, 12), 1700); put(tremolo(['E4', 'G4', 'C#5'], 1.8, 0.15, 12, 3200, 1.5, 0.02), 27.1); [put(field(0.16 + 0.045 * j), 27.12 + 0.3 * j) for j in range(6)]; put(riser(1.5, 0.16, 300, 6000), 27.42); put(swell_cym(1.4, 0.26), 27.52); hn([('A3', 0, 1), ('C#4', 1, 1), ('E4', 2, 1), ('G4', 3, 1.7)], 27.42, 0.30, 0.30)
# 14-15. it lifts: the whole tune, the whole orchestra
F = 0.36; X = 28.94
put(boom(3.2, 0.70, 55, 28), X); put(cymbal(0.24, 3.0), X); [put(timp(hz('D2') * 2, 0.5), a) for a in (X, X + 8 * F)]
tune(horn, cut(TH, 0, 8), X, 0.60, F, -0.15); tune(vln, up(cut(TH, 0, 8)), X, 0.40, F, 0.15); tune(horn, [('F#3', 0, 3), ('D4', 3, 2), ('B3', 5, 3)], X, 0.30, F, -0.35)
sq(['D2', 'A2', 'D3', 'F#3', 'A3'], X, 3 * F, 0.44, 0.02, 0.2, 2600); sq(['B1', 'F#2', 'D3', 'F#3', 'B3'], X + 3 * F, 3 * F, 0.40, 0.04, 0.2, 2400); sq(['A1', 'E2', 'C#3', 'E3', 'A3'], X + 6 * F, 2 * F, 0.40, 0.04, 0.2, 2400)
arp([['D4', 'F#4', 'A4', 'D5', 'A4', 'F#4'], ['B3', 'D4', 'F#4', 'B4', 'F#4', 'D4'], ['A3', 'C#4', 'E4', 'A4']], X, F / 2, 0.17, harp, 0.35); put(brass(['D3', 'A3', 'F#4'], 1.0, 0.32, 0.05, 0.3, 2400), X)
# 16. the shutter: one chord held in the air
sq(['G2', 'D3', 'B3', 'F#4', 'A4'], 31.82, 0.42, 0.30, 0.03, 0.02, 2600); put(cymbal(0.07, 1.2), 32.27); put(pad(['G2', 'D3', 'A3', 'B3', 'F#4'], 1.3, 0.24, 0.05, 0.6), 32.3); cel([('F#5', 0, .8), ('A5', .5, .7), ('D6', 1, .8)], 32.34, 0.17, 0.3)
# 17-18. a hundred and twenty feet; but it did not end
arp([['G2', 'D3', 'B3', 'D3'], ['A2', 'E3', 'C#4', 'E3'], ['F#2', 'D3', 'A3', 'D3']], 33.08, 0.155, 0.28); tune(wh, [('B4', 0, 1), ('D5', 1, 1), ('E5', 2, 1), ('F#5', 3, 2.2)], 33.1, 0.050, 0.31, 0.3); put(pizz(hz('D3'), 0.42), 34.40); put(pizz(hz('A2'), 0.42), 34.62)
sq(['B2', 'F#3', 'D4'], 34.95, 0.75, 0.20, 0.08, 0.15, 1800); sq(['G2', 'D3', 'B3', 'E4'], 35.68, 0.7, 0.26, 0.05, 0.08, 2100); ost(34.98, 36.36, ['B1', 'G1', 'A1'], 0.15, 0.24, 0.8, (0, 12, 7, 12), 1500); put(swell_cym(0.8, 0.18), 35.56); put(riser(0.8, 0.10, 300, 5000), 35.56)
# 19-21. three more flights, each a step higher
for j, (a, d, ch, m) in enumerate(((36.36, .94, ['D2', 'A2', 'F#3', 'D4'], 'A4'), (37.3, .95, ['E2', 'B2', 'G3', 'E4'], 'B4'), (38.25, .75, ['F#2', 'A2', 'A3', 'F#4'], 'D5'))):
    put(boom(1.2, 0.36 + .06 * j, 55, 32), a); put(cymbal(0.09 + .03 * j, 1.4), a); sq(ch, a, d - .04, 0.34 + .03 * j, 0.02, 0.1, 2600); put(brass(ch[1:], d * .8, 0.28 + .04 * j, 0.04, 0.2, 2500), a); tune(vln, [(m, 0, 1), (m, 1, .5), (m, 1.5, .5), (m, 2, .9)], a, 0.30, d / 3, 0.15); ost(a, a + d, [ch[0]], d / 6, 0.26, 0.2, (12, 24, 19, 24), 2200)
# 22. the long one: the second half of the tune, all the way up
Y = 39.0; F2 = 0.285
tune(horn, cut(TH, 8, 16), Y, 0.56, F2, -0.15); tune(vln, up(cut(TH, 8, 16)), Y, 0.40, F2, 0.15); sq(['G2', 'D3', 'B3', 'D4'], Y, 3 * F2, 0.40, 0.03, 0.2, 2500); sq(['A2', 'E3', 'C#4', 'G4'], Y + 3 * F2, 2 * F2, 0.40, 0.03, 0.15, 2500); sq(['D2', 'A2', 'F#3', 'D4', 'A4'], Y + 5 * F2, 1.0, 0.42, 0.03, 0.35, 2600); put(cymbal(0.20, 2.6), Y + 5 * F2); put(boom(2.4, 0.5, 55, 29), Y + 5 * F2); put(timp(hz('D3'), 0.4), Y + 5 * F2); hrp(['D4', 'F#4', 'A4', 'D5', 'F#5', 'A5', 'D6'], Y + 5 * F2, 0.07, 0.17)
# 23. up through the years
ost(41.34, 44.7, ['B2', 'G2', 'D3', 'A2', 'B2', 'G2', 'A2'], 0.16, 0.24, 0.6, (0, 7, 12, 7), 2100); sq(['B2', 'F#3', 'D4'], 41.32, 0.95, 0.24, 0.1, 0.2, 1900); sq(['G2', 'D3', 'B3'], 42.25, 0.75, 0.26, 0.1, 0.2, 2000); sq(['D3', 'A3', 'F#4'], 43.0, 0.75, 0.28, 0.1, 0.2, 2200); sq(['A2', 'E3', 'C#4', 'A4'], 43.75, 0.95, 0.31, 0.1, 0.15, 2400); tune(horn, [('F#4', 0, 1), ('D4', 1, .5), ('E4', 1.5, .5), ('G4', 2, 1.5), ('F#4', 3.5, .5), ('A4', 4, 2), ('B4', 6, 1), ('C#5', 7, 1)], 41.36, 0.36, 0.41, -0.1); put(swell_cym(1.0, 0.2), 43.75)
# 24. today
put(boom(1.8, 0.34, 55, 32), 44.76); arp([['D3', 'A3', 'F#4', 'A3', 'D4', 'A3'], ['G2', 'D3', 'B3', 'D3', 'G3', 'D3']], 44.76, 0.15, 0.32); sq(['D3', 'A3', 'F#4'], 44.75, 0.9, 0.24, 0.05, 0.2, 2200); sq(['G2', 'D3', 'B3', 'D4'], 45.65, 0.9, 0.26, 0.05, 0.2, 2200); tune(wh, [('A5', 0, 1), ('F#5', 1, .5), ('G5', 1.5, .5), ('B5', 2, 1), ('A5', 3, 1.6)], 44.8, 0.055, 0.4, 0.3)
# 25. the hill: the tune once more, warm, and home
E = 0.42; Z = 46.6
tune(horn, cut(TH, 8, 13), Z, 0.34, E, -0.15); pn([('D3', 0, .7), ('A3', .5, .5), ('F#4', 1, .6), ('B2', 2, .7), ('F#3', 2.5, .5), ('D4', 3, .6), ('G2', 4, .7), ('D3', 4.5, .5), ('A2', 5, .7)], Z, 0.26, E, 0.1); sq(['D3', 'A3', 'F#4'], Z - .1, 0.95, 0.20, 0.15, 0.25, 1700); sq(['B2', 'F#3', 'D4'], Z + 2 * E, 0.85, 0.21, 0.15, 0.25, 1700); sq(['G2', 'D3', 'B3', 'E4'], Z + 4 * E, 0.44, 0.24, 0.1, 0.15, 1900); put(swell_cym(0.9, 0.2), 47.9)
R = 48.78; put(boom(3.2, 0.56, 55, 28), R); put(cymbal(0.18, 2.8), R); tune(horn, [('D5', 0, 5)], R, 0.40, E, -0.15); tune(vln, [('D5', 0, 2), ('F#5', 2, 1), ('A5', 3, 2.6)], R, 0.30, E, 0.15); sq(['D2', 'A2', 'D3', 'F#3', 'A3', 'D4'], R, 2.0, 0.40, 0.04, 0.5, 2500); hrp(['D4', 'F#4', 'A4', 'D5', 'F#5', 'A5', 'D6'], R, 0.08, 0.17); cel([('A5', 0, .7), ('D6', 1, .8), ('E6', 2, .8), ('A6', 3, .9)], 49.7, 0.15, 0.30); put(timp(hz('D3'), 0.36), R); put(timp(hz('D3'), 0.22), R + 1.68)
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.0), (2.4, 1.0), (2.8, 1.25), (4.8, 1.2), (7.6, 1.15), (15.0, 1.25), (18.0, 1.2), (18.4, 1.4), (24.4, 1.35), (27.0, 1.3), (28.8, 1.1), (29.0, 1.2), (31.7, 1.3), (32.3, 1.7), (36.0, 1.4), (36.4, 1.15), (41.2, 1.15), (41.6, 1.35), (47.8, 1.3), (48.8, 0.95), (51.15, 1.0), (51.45, 0.0), (51.6, 0.0)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
OUT = [(-0.3, 2.5, 1), (4.85, 10.35, .8), (15.1, 18.0, 1), (20.1, 22.4, 1), (24.5, 32.27, 1), (33.0, 44.7, 1), (46.45, 51.3, .9)]; bed(air(70, 650), OUT, 0.0060, -0.35); bed(air(90, 1400), OUT, 0.0042, 0.35)   # open air
INS = [(2.45, 4.9, 1), (10.3, 15.15, 1), (17.95, 20.15, 1), (22.35, 24.6, 1), (44.7, 46.5, 1)]; bed(air(60, 420), INS, 0.0050, 0.1)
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


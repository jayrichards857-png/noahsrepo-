# ================= OWNEY, THE MAIL DOG: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, in G: a railway rag for banjo, fiddle, clarinet, cornet, mouth organ and tuba over brushes that chug like a train.
# One tune goes the whole way round the world with the dog, and each port hands it to a different instrument.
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

B = 0.5
low = lambda x, f=420: norm(filt(x, 30, f))
def tkk(vel=1.0, f=2500, seed=2): n = int(.07 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 190) + .6 * np.sin(2 * np.pi * f * .43 * t) * np.exp(-t * 120) + .5 * filt(np.random.default_rng(seed).standard_normal(n), 1500, 7000) * np.exp(-t * 260))
def clack(vel=1.0, seed=3): r = np.random.default_rng(seed); n = int(.32 * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((410, 1, 38), (980, .7, 44), (1730, .5, 52), (3120, .3, 60))) + .8 * filt(r.standard_normal(n), 400, 5000) * np.exp(-t * 90))
def ding(vel=1.0, f=2093, d=1.1): n = int(d * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 4.5) + .45 * np.sin(2 * np.pi * f * 2.74 * t) * np.exp(-t * 8) + .2 * np.sin(2 * np.pi * f * 5.3 * t) * np.exp(-t * 16)) * np.minimum(1, (d - t) / .1).clip(0, 1)
def horn2(d=.3, f=330, vel=1.0, seed=4):   # a 1930s car horn: two reeds, nasal and a little sour
    n = int(d * SR); t = tt(n); x = sum((2 * ((q * t + .13 * k) % 1) - 1) for k, q in enumerate((f, f * 1.262))) + .1 * filt(np.random.default_rng(seed).standard_normal(n), 400, 3000); return vel * norm(filt(np.tanh(x * 1.6), 320, 2300, 2)) * seg(n, .012, .05)
def motor(d, f0=24, f1=24, vel=1.0, seed=8):   # an old four-cylinder engine: soft puffs, a valve tick, a low hum
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); ph = np.cumsum(np.linspace(f0, f1, n)) / SR; p = np.exp(-(ph % 1) * 7); return vel * norm(filt(r.standard_normal(n), 60, 900) * p + .30 * filt(r.standard_normal(n), 1400, 4200) * np.exp(-((ph * .5) % 1) * 26) + .5 * np.sin(2 * np.pi * ph * 2) * .4)
def tbell(vel=1.0): n = int(.9 * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((1180, 1, 5), (1790, .6, 7), (2950, .5, 9), (4180, .25, 13))))
def passby(d=1.8, vel=1.0, seed=12): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); e = np.exp(-((t - d / 2) / (d * .2)) ** 2); return vel * norm((filt(r.standard_normal(n), 60, 900) + .4 * filt(r.standard_normal(n), 900, 4000) * e) * e + .5 * motor(d, 40, 30, 1.0, seed) * e)
def traffic(d, vel=1.0, seed=11): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 45, 380) * (.6 + .4 * np.sin(2 * np.pi * .31 * t + seed)) + .25 * filt(r.standard_normal(n), 380, 1600) * (.5 + .5 * np.sin(2 * np.pi * .43 * t)) + .5 * motor(d, 21, 23, 1.0, seed) + .4 * motor(d, 28, 26, 1.0, seed + 1))
def scribble(d, vel=1.0, seed=9): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 1700, 6500) * (.55 + .45 * np.abs(np.sin(2 * np.pi * 9 * t + seed)))) * seg(n, .015, .03)
def popx(vel=1.0, f=520): n = int(.13 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * t / .13)) / SR) * np.exp(-t * 26)) * np.minimum(1, t / .003)
walla = lambda d, seed: fade(murmur(d, 1.0, seed, 9), .15, .25)
grum = lambda d, seed: fade(low(murmur(d, 1.0, seed, 14), 1500), .12, .2)
walkn = lambda t0, t1, seed, vol=.026, dt=.44: [fx.add(low(boot(1.0, seed + j), 2100), t0 + .08 + dt * j, vol * (.8 + .4 * hsh(j, seed)), .06 * (-1) ** j) for j in range(int((t1 - t0 - .05) / dt))]
def coo(vel=1.0, seed=1, f=520):   # a baby's small vowel: one soft voice gliding up and back
    r = np.random.default_rng(seed); d = .34 + .14 * r.random(); n = int(d * SR); t = tt(n); g = f * (1 + .16 * np.sin(np.pi * np.clip(t / d, 0, 1)) + .012 * np.sin(2 * np.pi * 6 * t)); ph = 2 * np.pi * np.cumsum(g) / SR; return vel * norm(np.sin(ph) + .42 * np.sin(2 * ph) + .16 * np.sin(3 * ph) + .05 * filt(r.standard_normal(n), 800, 3000)) * seg(n, .06, .14)
def giggle(vel=1.0, seed=1, f=640):   # a child laughing: a few quick, falling syllables
    r = np.random.default_rng(seed); n = int(.62 * SR); x = np.zeros(n)
    for k in range(5): c = coo(1.0, seed + k, f * (1.12 - .06 * k) * (1 + .04 * r.random())); c = c[:int(.095 * SR)] * seg(int(.095 * SR), .012, .05); i = int(.112 * k * SR); x[i:i + len(c)] += c * (1 - .13 * k)
    return vel * norm(x)
def bulb(vel=1.0, seed=2):   # a press camera: the shutter, then the soft pop of a flashbulb
    r = np.random.default_rng(seed); n = int(.34 * SR); t = tt(n); x = .8 * filt(r.standard_normal(n), 300, 3800) * np.exp(-t * 34) + .5 * np.sin(2 * np.pi * 210 * t) * np.exp(-t * 40); a = shutter(1.0); x[:len(a)] += .8 * a; return vel * norm(x)
def powder(vel=1.0): n = int(.9 * SR); t = tt(n); r = np.random.default_rng(3); return vel * norm(filt(r.standard_normal(n), 120, 5200) * np.exp(-t * 11) + .7 * filt(r.standard_normal(n), 50, 300) * np.exp(-t * 7)) * np.minimum(1, t / .004)
def pram(d, vel=1.0, seed=6):   # hard rubber wheels, wire spokes and a springy frame
    n = int(d * SR); t = tt(n); x = .8 * low(wheels(d, 1.0, seed), 900)[:n]; r = np.random.default_rng(seed)
    for k in range(int(d * 6.4)): i = int((k + .35 * r.random()) / 6.4 * SR); q = tkk(1.0, 2900 + 900 * r.random(), seed + k); m = min(len(q), n - i); x[i:i + m] += .22 * r.random() * q[:m]
    return vel * norm(x)
def rip(vel=1.0, seed=4): r = np.random.default_rng(seed); n = int(.13 * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 1400, 8500) * (.35 + .65 * (np.sin(2 * np.pi * 95 * t + 5 * t * 40) > 0)) * np.interp(t, [0, .02, .10, .13], [0, .6, 1, 0]))
def chalk(d, vel=1.0, seed=4): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 1100, 5200) * (.6 + .4 * np.sin(2 * np.pi * 27 * t)) + .10 * np.sin(2 * np.pi * 2350 * t) * (np.sin(2 * np.pi * 27 * t) > .4)) * seg(n, .01, .03)
def oldphone(d=.9, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm((np.sin(2 * np.pi * 1290 * t) + .8 * np.sin(2 * np.pi * 1615 * t) + .4 * np.sin(2 * np.pi * 3420 * t)) * np.exp(-((t * 21) % 1) * 3.2)) * seg(n, .01, .22)
def pressm(d, vel=1.0, seed=5):   # a rotary press: a heavy turning rumble with a clatter four times a turn
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); p = (t * 4.65) % 1; return vel * norm(filt(r.standard_normal(n), 50, 420) * (.6 + .4 * np.exp(-p * 5)) + .55 * filt(r.standard_normal(n), 900, 4200) * np.exp(-p * 15) + .3 * filt(r.standard_normal(n), 1800, 7000) * np.exp(-((p + .5) % 1) * 22) + .3 * np.sin(2 * np.pi * 58 * t))
def typer(t0, t1, seed, vol, pan):   # a typewriter: uneven keys, a bell, a carriage
    r = np.random.default_rng(seed); a = t0; k = 0
    while a < t1:
        fx.add(tkk(1.0, 1700 + 700 * r.random(), seed + k), a, vol * (.6 + .5 * r.random()), pan); a += .075 + .09 * r.random() + (.16 if r.random() < .12 else 0); k += 1
gasp = lambda seed: shaped(filt(np.random.default_rng(seed).standard_normal(int(.42 * SR)), 700, 3600), [(0, 0), (.22, 1), (.36, .15), (.42, 0)]) * .5
bstep = lambda t0, t1, seed, vol, dt=.40: [fx.add(low(boot(1.0, seed + j), 1700), t0 + .06 + dt * j, vol * (.8 + .4 * hsh(j, seed)), .1 * (-1) ** j) for j in range(int((t1 - t0 - .05) / dt))]

def whistle(d, vel=1.0, fs=(440, 554, 659, 830), seed=4): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); b = 1 - 0.05 * np.exp(-t * 16) - 0.05 * np.clip((t - d + 0.2) / 0.2, 0, 1); ph = 2 * np.pi * np.cumsum(b) / SR; return vel * norm(sum(np.sin(f * ph) + 0.3 * np.sin(2 * f * ph) for f in fs) + 0.8 * filt(r.standard_normal(n), 800, 6000)) * np.minimum(1, t / 0.05) * np.clip((d - t) / 0.12, 0, 1)
def steamhorn(d=1.6, vel=1.0, f=116): n = int(d * SR); t = tt(n); return vel * norm(sum(np.sin(2 * np.pi * f * h * t * (1 + .0008 * np.sin(5 * t))) / h ** .8 for h in (1, 1.5, 2, 3, 4, 5)) + .15 * filt(np.random.default_rng(6).standard_normal(n), 150, 1200)) * np.minimum(1, t / .14) * np.clip((d - t) / .35, 0, 1)
def hoof(vel=1.0, seed=1, f=210): r = np.random.default_rng(seed); n = int(0.13 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * r.uniform(.9, 1.1) * t) * np.exp(-t * 55) + 0.5 * filt(r.standard_normal(n), 200, 1700) * np.exp(-t * 60)) * np.minimum(1, t / 0.0015)
def chuff(vel=1.0, seed=1, d=0.24): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 90, 1700) + 0.35 * filt(r.standard_normal(n), 1700, 6000)) * np.minimum(1, t / 0.012) * np.exp(-t * 13)
def bark(vel=1.0, seed=9, f=430): n = int(0.17 * SR); t = tt(n); fr = f * (1 + 0.6 * np.exp(-t * 30)) - 700 * t; x = 2 * ((np.cumsum(fr) / SR) % 1) - 1; return vel * norm(filt(x, 350, 2200) + 0.3 * filt(np.random.default_rng(seed).standard_normal(n), 500, 3000)) * np.sin(np.pi * t / 0.17) ** 0.6
def pant(dur, vel=1.0, rate=4.4, seed=3):   # quick breathy in-outs
    r = np.random.default_rng(seed); n = int(dur * SR); x = np.zeros(n)
    for k, at in enumerate(np.arange(0, dur - 0.1, 1 / rate)): m = int(0.1 * SR); tm = tt(m); b = filt(r.standard_normal(m), 900 if k % 2 else 1300, 5200) * np.sin(np.pi * tm / 0.1) ** 2; i = int(at * SR); x[i:i + m] += b * (0.7 if k % 2 else 1.0)
    return vel * norm(x)
def paw(vel=1.0, seed=1): r = np.random.default_rng(seed); n = int(.07 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 190 * t) * np.exp(-t * 90) + .5 * filt(r.standard_normal(n), 400, 2600) * np.exp(-t * 110) + .35 * np.sin(2 * np.pi * r.uniform(3100, 4300) * t) * np.exp(-t * 260))
paws = lambda t0, t1, rate, vol, seed=1, pan=0.0: [fx.add(paw(1.0, seed + j), t0 + j / rate + .012 * hsh(j, seed), vol * (.7 + .5 * hsh(j, seed + 2)), pan) for j in range(int((t1 - t0) * rate))]
tagj = lambda t0, t1, rate, vol, seed=1, pan=0.0: [fx.add(jingle(1.0, seed + j), t0 + j / rate + .02 * hsh(j, seed + 5), vol * (.55 + .6 * hsh(j, seed + 3)), pan + .15 * (-1) ** j) for j in range(int((t1 - t0) * rate))]
def rails(d, vel=1.0, seed=6, gap=.60):   # a carriage over jointed track: the rolling, and two pairs of wheels at every joint
    r = np.random.default_rng(seed); n = int(d * SR); x = .55 * low(wheels(d, 1.0, seed), 520)[:n]; a = .08
    while a < d - .3:
        for o, g in ((0, 1.0), (.105, .8), (.30, .55), (.405, .45)):
            q = low(thud(1.0, seed + int(a * 9), 150), 1300) * g * r.uniform(.8, 1.1); i = int((a + o) * SR); m = min(len(q), n - i); (m > 0) and x.__setitem__(slice(i, i + m), x[i:i + m] + .55 * q[:m])
        a += gap * 1.32
    return vel * norm(x)
chuffs = lambda t0, t1, dt, vol, pan=0.0, seed=1: [fx.add(chuff(1.0, seed + j, .20), t0 + j * dt, vol * (1.0 if j % 4 == 0 else .68), pan) for j in range(int((t1 - t0) / dt))]
clop = lambda t0, t1, rate, vol, seed=1, pan=0.0: [fx.add(hoof(1.0, seed + j, 190 + 60 * (j % 2)), t0 + j / rate + .02 * hsh(j, seed), vol * (.7 + .5 * hsh(j, seed + 1)), pan) for j in range(int((t1 - t0) * rate))]
sea = lambda d, seed: fade(low(waves(d, 1.0, 3.6, seed), 1800), .12, .25)
# 1. a dog in the doorway of a mail car, doing forty miles an hour
fx.add(fade(rails(4.35, 1.0, 6), .02, .18), 0, .085, .1); chuffs(0.0, 2.2, .2663, .020, -.3); chuffs(2.2, 4.25, .2663, .040, -.2, 30); fx.add(fade(wind(4.3, 1.0, 12, 480), .05, .3), 0, .020, .2); tagj(.05, 1.6, 5.0, .012, 3); fx.add(pant(1.5, 1.0, 4.6), .15, .010, 0); fx.add(bark(1.0, 9), .10, .030, 0); fx.add(whistle(.34, 1.0), 2.62, .030, -.3); fx.add(whistle(.85, 1.0), 3.08, .036, -.25)
# 2. straight past the ticket collector
fx.add(grum(2.1, 31), 4.22, .022, .3); paws(4.28, 6.24, 7.6, .034, 5); tagj(4.3, 6.2, 5.0, .013, 20); fx.add(gasp(5), 5.02, .034, -.4); fx.add(low(creak(.2, 1.0, 260, 21), 1800), 4.9, .012, -.4); fx.add(hiss(.8, 1.0), 4.4, .006, .5); fx.add(ding(1.0, 1568, .9), 5.44, .018, -.2)
# 3. his name was Owney
[fx.add(low(soft(1.0, 40 + j), 1500), 6.4 + .52 * j, .012, .5) for j in range(3)]; clop(6.3, 8.2, 3.4, .010, 3, .6); fx.add(low(wheels(1.9, 1.0, 8), 900), 6.28, .012, .6); fx.add(bark(1.0, 12, 470), 7.62, .030, .25); [fx.add(silk(.12, 1.0, 60 + j), 6.5 + .19 * j, .006, .25) for j in range(8)]
# 4. Albany
fx.add(fade(low(wheels(1.9, 1.0, 13), 1400), .06, .15), 8.32, .040, .35); clop(8.34, 10.2, 5.2, .026, 11, .3); clop(8.42, 10.2, 3.6, .016, 31, -.2); paws(8.34, 10.2, 6.6, .024, 40, -.2); fx.add(tbell(1.0), 8.66, .022, .5); fx.add(tbell(1.0), 8.88, .018, .5); fx.add(fade(walla(1.9, 33), .05, .1), 8.32, .010, 0); fx.add(bigben(349.2, 2.0), 9.0, .022, -.5)
# 5. into the post office
paws(10.22, 13.2, 4.6, .030, 60); fx.add(low(creak(.5, 1.0, 190, 25), 1600), 10.3, .016, 0); [(fx.add(paper(1.0, .12), 10.4 + .42 * k, .012, .5 * (-1) ** k), fx.add(low(tap(1.0), 1800), 10.5 + .42 * k, .010, .5 * (-1) ** k)) for k in range(6)]; fx.add(stampx(1.0), 10.72, .034, .5); fx.add(stampx(1.0), 11.10, .030, .5); fx.add(grum(.9, 36), 11.6, .020, -.3); [fx.add(tkk(1.0, 1400 if j % 2 else 1150, 20 + j), 10.36 + .5 * j, .010, .4) for j in range(6)]
[fx.add(shaped(filt(np.random.default_rng(90 + j).standard_normal(int(.07 * SR)), 900, 4200), [(0, 0), (.02, 1), (.07, 0)]), a, .020, 0) for j, a in enumerate((11.02, 11.14, 11.30, 11.42, 11.60, 11.72))]   # sniffing
# 6. let him stay
fx.add(clink(1.0, 5), 13.78, .020, .2); fx.add(low(scrape(.16, 1.0, 5), 2200), 13.74, .016, .2); [fx.add(low(tap(1.0), 900), 13.70 + .12 * j, .018, -.2) for j in range(11)]; fx.add(pant(.9, 1.0, 4.6, 5), 14.1, .008, 0); [fx.add(silk(.18, 1.0, 70 + j), 13.9 + .35 * j, .010, .1) for j in range(3)]; fx.add(low(giggle(1.0, 54, 205), 1300), 14.3, .020, -.4)
# 7. the mailbags
paws(15.14, 15.9, 4.4, .028, 80); fx.add(shaped(whoosh(.4, 1.0), [(0, .1), (.2, 1), (.4, .1)]), 15.98, .024, .2); fx.add(low(thud(1.0, 23, 95), 620), 16.44, .100, .3); fx.add(silk(.4, 1.0, 66), 16.44, .034, .3); fx.add(low(creak(.3, 1.0, 150, 26), 1200), 16.6, .014, .3); [fx.add(low(tap(1.0), 800), 16.95 + .15 * j, .016, .4) for j in range(9)]; fx.add(jingle(1.0, 7), 16.46, .016, .3); [fx.add(paper(1.0, .12), 15.3 + .5 * k, .009, -.5) for k in range(6)]
# 8. onto the mail train
fx.add(fade(grum(2.7, 38), .1, .2), 18.5, .020, -.4); fx.add(ding(1.0, 1318, .8), 18.62, .016, -.6); fx.add(ding(1.0, 1318, .8), 18.92, .014, -.6); fx.add(hiss(1.2, 1.0), 18.55, .008, .5); [fx.add(low(boot(1.0, 80 + j), 2000), 18.58 + .30 * j, .032, .1) for j in range(4)]; paws(18.6, 20.5, 7.2, .024, 90, .1); fx.add(shaped(whoosh(.42, 1.0), [(0, .1), (.22, 1), (.42, .1)]), 19.70, .030, .2); fx.add(low(thud(1.0, 26, 120), 900), 20.10, .080, .35); fx.add(silk(.25, 1.0, 68), 20.10, .024, .35)
fx.add(shaped(whoosh(.45, 1.0), [(0, .1), (.22, 1), (.45, .1)]), 20.42, .026, .2); fx.add(low(thud(1.0, 28, 110), 1100), 20.86, .070, .3); fx.add(jingle(1.0, 9), 20.88, .018, .3); fx.add(whistle(.55, 1.0), 20.72, .024, -.4)
# 9. across America
fx.add(fade(rails(1.7, 1.0, 9), .04, .1), 21.28, .046, -.1); chuffs(21.3, 22.9, .19, .040, -.35, 60); fx.add(fade(wind(1.7, 1.0, 14, 420), .06, .15), 21.28, .022, .3); fx.add(whistle(.9, 1.0), 21.62, .034, -.3)
# 10. sorting on the move
fx.add(fade(rails(1.6, 1.0, 11, .5), .03, .1), 22.88, .080, 0); [(fx.add(paper(1.0, .12), 22.98 + .24 * k, .022, .4 * (-1) ** k), fx.add(low(tap(1.0), 2000), 23.06 + .24 * k, .012, .4 * (-1) ** k)) for k in range(6)]; [fx.add(tkk(1.0, 2300, 40 + j), 23.0 + .31 * j, .006, .2) for j in range(5)]
# 11. Tacoma
fx.add(sea(2.4, 5), 24.38, .040, .3); [fx.add(gull(1.0, .42), a, .016, p) for a, p in ((24.55, -.5), (24.95, .4), (25.9, .2), (26.2, .6))]; fx.add(fade(walla(2.4, 39), .1, .2), 24.36, .014, .1); fx.add(steamhorn(1.25, 1.0, 98), 25.42, .070, .3); fx.add(low(creak(.7, 1.0, 110, 27), 900), 24.9, .012, .5)
# 12. up the gangway
fx.add(sea(2.95, 7), 26.66, .032, .3); paws(26.72, 27.5, 7.4, .030, 100, -.1); [fx.add(low(paw(1.0, 120 + j), 1500), 27.55 + j / 6.4, .046, .1 + .03 * j) for j in range(12)]; tagj(26.8, 29.4, 4.0, .011, 40); fx.add(shaped(crowd(2.8, 1.0, 9, 1.05), [(0, .3), (.8, 1), (2.2, .8), (2.8, 0)]), 26.72, .018, -.3); fx.add(shaped(claps(2.7, 1.0, 6, 50), [(0, 0), (.6, 1), (2.0, .8), (2.7, 0)]), 26.8, .014, -.4); [fx.add(low(creak(.3, 1.0, 180, 28 + k), 1200), 27.7 + .55 * k, .014, .2) for k in range(3)]; fx.add(gull(1.0, .4), 28.3, .012, .5)
# 13. out at sea
fx.add(sea(1.65, 9), 29.52, .066, 0); fx.add(fade(wind(1.6, 1.0, 15, 500), .08, .15), 29.54, .030, -.2); fx.add(steamhorn(1.0, 1.0, 98), 29.62, .034, -.2); [fx.add(gull(1.0, .42), a, .014, p) for a, p in ((29.9, .5), (30.6, -.5))]; fx.add(shaped(hiss(.7, 1.0), [(0, 0), (.25, 1), (.7, 0)]), 30.3, .012, .1)
# 14. round the globe
fx.add(low(wheels(1.6, 1.0, 17), 420), 31.08, .024, 0); [(fx.add(popx(1.0, 480 * 2 ** (k / 6)), a, .034, p)) for k, (a, p) in enumerate(((31.10, -.1), (31.42, .2), (31.61, .2), (31.76, .1), (32.22, 0)))]; fx.add(low(creak(.5, 1.0, 140, 29), 900), 31.5, .010, -.3)
# 15. customs
fx.add(grum(1.2, 40), 32.72, .014, .2); [fx.add(jingle(1.0, 50 + j), a, .022, -.1) for j, a in enumerate((33.02, 33.16, 33.34))]; fx.add(stampx(1.0), 33.52, .070, .4); fx.add(low(tap(1.0), 1000), 32.9, .014, 0); fx.add(low(tap(1.0), 1000), 33.05, .014, 0); fx.add(paper(1.0, .16), 33.28, .020, .3)
# 16-19. four quays
[(fx.add(shaped(whoosh(.24, 1.0), [(0, .1), (.12, 1), (.24, .1)]), a - .10, .020, p), paws(a, b, 7.6, .030, 140 + 9 * k), tagj(a, b, 5.5, .012, 60 + 8 * k), fx.add(sea(b - a + .1, 11 + k), a - .02, .020, .3), fx.add(fade(walla(b - a + .08, 41 + k), .05, .08), a - .02, .016, -.2)) for k, (a, b, p) in enumerate(((33.98, 34.94, -.3), (34.98, 35.6, .3), (35.64, 36.36, -.3), (36.40, 37.52, .3)))]
fx.add(tbell(1.0), 34.36, .008, .5); fx.add(ding(1.0, 988, 1.0), 35.12, .008, -.5); fx.add(steamhorn(.6, 1.0, 147), 36.7, .010, .5)
# 20. souvenirs
fx.add(fade(walla(1.35, 46), .05, .1), 37.52, .012, .2); [(fx.add(clink(1.0, 6 + k), a, .026, p), fx.add(jingle(1.0, 70 + k), a + .03, .022, p)) for k, (a, p) in enumerate(((38.02, -.2), (38.42, .2), (39.30, -.2), (39.72, .2)))]; [fx.add(low(tap(1.0), 800), 37.6 + .15 * j, .010, -.1) for j in range(16)]; fx.add(grum(1.3, 47), 38.84, .012, -.2); fx.add(pant(2.3, 1.0, 4.6, 7), 37.7, .006, 0)
# 21. click, click, click
[(fx.add(clack(1.0, 5 + k), a, .042, .3 * (-1) ** k), fx.add(clink(1.0, 12 + k), a + .01, .026, .3 * (-1) ** k)) for k, a in enumerate((40.2, 40.45, 40.72, 40.98, 41.3, 41.52, 41.74, 42.1, 42.38))]
# 22. a shake like a sleigh
[(fx.add(jingle(1.0, 90 + j), 42.76 + .043 * j, .050 * np.sin(np.pi * (j + 1) / 25) ** .7, .3 * (-1) ** j), fx.add(clink(1.0, 30 + j), 42.78 + .043 * j, .016 * np.sin(np.pi * (j + 1) / 25), .3 * (-1) ** (j + 1))) for j in range(24)]; fx.add(flap(1.0, 1.0, 17), 42.78, .030, .1); tagj(43.82, 44.04, 9, .014, 130)
# 23. one tag too many
[(fx.add(low(paw(1.0, 160 + j), 900), 44.12 + .33 * j, .060, 0), fx.add(jingle(1.0, 140 + j), 44.14 + .33 * j, .026 + .003 * j, 0), fx.add(clink(1.0, 60 + j), 44.17 + .33 * j, .014, .2)) for j in range(5)]; [fx.add(jingle(1.0, 170 + j), 45.95 + .055 * j, .030, .2 * (-1) ** j) for j in range(10)]; fx.add(low(thud(1.0, 31, 85), 500), 46.40, .110, 0); fx.add(clack(1.0, 7), 46.42, .050, 0); fx.add(shaped(low(filt(np.random.default_rng(77).standard_normal(int(.6 * SR)), 300, 1600), 1500), [(0, 0), (.14, 1), (.6, 0)]), 46.56, .020, 0); fx.add(gasp(8), 46.55, .026, -.4)
# 24. the harness
fx.add(fade(low(room(2.7, 44), 600), .1, .2), 47.16, .006); [fx.add(tkk(1.0, 1400 if j % 2 else 1150, 60 + j), 47.4 + .5 * j, .014, .3) for j in range(5)]; fx.add(low(creak(.5, 1.0, 240, 30), 1700), 47.44, .022, .1); fx.add(silk(.4, 1.0, 72), 47.42, .020, .1); fx.add(clack(1.0, 9), 48.00, .050, .1); fx.add(clack(1.0, 11), 48.10, .036, .2); [fx.add(jingle(1.0, 190 + j), 48.12 + .066 * j, .026, .3 * (-1) ** j) for j in range(18)]; fx.add(scribble(.6, 1.0, 35), 48.9, .008, -.5)
# 25. three cheers
fx.add(shaped(crowd(2.15, 1.0, 8, 1.1), [(0, .3), (.35, 1), (1.6, .9), (2.15, 0)]), 49.76, .044, 0); fx.add(shaped(claps(2.1, 1.0, 7, 90), [(0, .2), (.4, 1), (1.6, .8), (2.1, 0)]), 49.78, .034, .2); paws(49.84, 51.8, 7.4, .024, 200); tagj(49.84, 51.8, 7.0, .020, 210); fx.add(whistle(.45, 1.0), 50.05, .014, .5); fx.add(bark(1.0, 15, 450), 50.55, .026, 0); fx.add(bark(1.0, 16, 470), 50.80, .022, 0)
# 26. hold still, please
fx.add(grum(1.0, 48), 51.84, .012, .2); fx.add(hiss(1.0, 1.0), 51.9, .005, .4); fx.add(tap(1.0), 52.40, .020, -.2); fx.add(shutter(1.0), 52.90, .070, -.2); fx.add(powder(1.0), 52.90, .150, -.3); fx.add(paper(1.0, .3), 53.26, .020, 0)
# 27. behind glass
[fx.add(soft(1.0, 40 + j), 54.0 + .58 * j, .014, .5 * (-1) ** j) for j in range(6)]; fx.add(fade(low(walla(3.6, 50), 1200), .3, .4), 53.92, .010, .3); fx.add(ding(1.0, 2637, 1.6), 54.62, .008, 0)
# 28. still on duty
fx.add(fade(low(walla(3.4, 51), 1200), .2, .8), 57.55, .008, -.3); [fx.add(soft(1.0, 50 + j), 57.9 + .62 * j, .010, .5 * (-1) ** j) for j in range(4)]; fx.add(low(whistle(.36, 1.0), 1500), 59.98, .012, -.5); fx.add(low(whistle(.7, 1.0), 1500), 60.42, .013, -.5)
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.0), (59.6, 1.0), (60.95, 0.35), (61.2, 0.0)]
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
def ub(f, d=.5, v=.4):   # an upright bass, plucked: a round low note with a little finger on it
    n = int((d + .12) * SR); t = tt(n); x = np.sin(2 * np.pi * f * t) + .55 * np.sin(4 * np.pi * f * t) * np.exp(-t * 5) + .28 * np.sin(6 * np.pi * f * t) * np.exp(-t * 8) + .12 * np.sin(8 * np.pi * f * t) * np.exp(-t * 12) + .25 * filt(np.random.default_rng(4).standard_normal(n), 300, 2200) * np.exp(-t * 110)
    return v * norm(x) * np.minimum(1, t / .004) * np.exp(-t * 2.8) * np.clip((d + .12 - t) / .12, 0, 1)
def mt(f, d, v=.25):   # a trumpet in a tight mute
    n = int((d + .07) * SR); t = tt(n); x = brass([f], d + .07, 1.0, .02, .07, 5200)[:n]; x = np.pad(x, (0, n - len(x))); return v * norm(filt(x, 850, 3000, 2) + .22 * filt(x, 200, 900, 2)) * (1 + .10 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - .12) / .15, 0, 1))
def brush(v=.1): return brushes(v, .16)
def brush(v=.1): return brushes(v, .16)
UP = lambda q, s: hz(q) * 2 ** (s / 12)
def fids(seq, t0, bt, v=.20, th=None, pan=.22):   # two fiddles; th = semitones for the second one, note by note (or one number)
    for k, (q, s, d) in enumerate(seq): put(fiddle(hz(q), d * bt * .96, v), t0 + s * bt, 1.0, pan); (th is not None) and put(fiddle(UP(q, th[k] if hasattr(th, '__len__') else th), d * bt * .96, v * .7), t0 + s * bt + .006, 1.0, -pan)
CH = {'F': ('F2', 'C2', ['A3', 'C4', 'F4']), 'Dm': ('D2', 'A1', ['A3', 'D4', 'F4']), 'Gm': ('G2', 'D2', ['A#3', 'D4', 'G4']), 'C7': ('C2', 'G2', ['A#3', 'E4', 'G4']), 'Bb': ('A#1', 'F2', ['A#3', 'D4', 'F4']), 'D7': ('D2', 'A2', ['C4', 'F#4', 'A4']), 'Bbm': ('A#1', 'F2', ['A#3', 'C#4', 'F4']), 'F7': ('F2', 'C2', ['A3', 'D#4', 'F4']), 'G7': ('G1', 'D2', ['B3', 'D4', 'F4']), 'A7': ('A1', 'E2', ['G3', 'C#4', 'E4']), 'Am': ('A1', 'E2', ['A3', 'C4', 'E4'])}
def gallop(t0, n, bt, v=.10, pan=-.3):   # wooden blocks: long-short, long-short, with a lift before every other beat
    for j in range(n): t = t0 + j * bt; put(woodblock(v, 620), t, 1.0, pan); put(woodblock(v * .62, 830), t + bt * .5, 1.0, -pan); put(woodblock(v * .72, 700), t + bt * .75, 1.0, pan)
def stride(chs, t0, bt, v=1.0, br_=1.0, per=2):   # left hand: a bass note, then the chord; brushes on the off-beat
    for j, c in enumerate(chs):
        a, f, ch = CH[c]
        for h in range(per // 2 if per > 1 else 1):
            t = t0 + (per * j + 2 * h) * bt; q = a if h % 2 == 0 else f; put(ub(hz(q), bt * .9, .44 * v), t); put(piano(hz(q), bt * 1.1, .42), t, .20 * v, -.2)
            [put(piano(hz(x), bt * .62, .40), t + bt + .004 * k, .15 * v, -.1 + .12 * k) for k, x in enumerate(ch)]; put(brush(.10 * br_), t + bt, 1.0, .25); put(hat(.03 * br_), t + .5 * bt, 1.0, .3); put(hat(.03 * br_), t + 1.5 * bt, 1.0, .3)

def bjo(f, d=.5, v=.2): x = pluck(f, d + .1, .72, .985); return v * norm(filt(x + .3 * pluck(f * 2.004, d + .1, .6, .97)[:len(x)], 260, 7000, 2) + .10 * filt(np.random.default_rng(5).standard_normal(len(x)), 600, 3500) * np.exp(-tt(len(x)) * 130)) * seg(len(x), .001, .08)   # a five-string banjo
def tuba(f, d, v=.3): n = int((d + .06) * SR); t = tt(n); ph = 2 * np.pi * f * np.cumsum(1 - .02 * np.exp(-t / .02)) / SR; x = np.sin(ph) + .62 * np.sin(2 * ph) + .34 * np.sin(3 * ph) + .16 * np.sin(4 * ph) + .07 * np.sin(5 * ph); return v * norm(x) * np.minimum(1, t / .02) * (.75 + .25 * np.exp(-t * 9)) * np.clip((d + .06 - t) / .07, 0, 1)
def harmo(f, d, v=.2):   # a mouth organ: two reeds a hair apart, cupped hands opening and closing
    n = int((d + .06) * SR); t = tt(n); s = sum((2 * ((f * k * np.cumsum(1 - .012 * np.exp(-t / .03)) / SR + p) % 1) - 1) * g for k, p, g in ((1, 0, 1), (1.004, .4, .8), (2.003, .2, .28))); x = filt(s, 420, 3400, 2) + .3 * filt(s, 180, 700, 2)
    return v * norm(x) * np.minimum(1, t / .03) * (1 + .26 * np.sin(2 * np.pi * 5.4 * t - 1) * np.clip((t - .10) / .12, 0, 1)) * np.clip((d + .06 - t) / .06, 0, 1)
CH = {'G': ('G2', 'D2', ['G3', 'B3', 'D4']), 'C': ('C2', 'G2', ['G3', 'C4', 'E4']), 'D7': ('D2', 'A2', ['F#3', 'C4', 'D4']), 'Em': ('E2', 'B1', ['G3', 'B3', 'E4']), 'Am': ('A1', 'E2', ['A3', 'C4', 'E4']), 'A7': ('A1', 'E2', ['G3', 'C#4', 'E4']), 'B7': ('B1', 'F#2', ['A3', 'B3', 'D#4']), 'G7': ('G2', 'D2', ['G3', 'B3', 'F4']), 'Cm': ('C2', 'G2', ['G3', 'C4', 'D#4'])}
def chug(t0, n, bt, v=.10, pan=.25):   # brushes as pistons: CHUFF-ka-chuk-ka
    for j in range(4 * n): put(brushes(v * (1.0, .38, .66, .42)[j % 4], .13 if j % 4 else .19), t0 + j * bt / 4, 1.0, pan * (-1) ** j)
def rag(chs, t0, bt, v=1.0, tb=1.0, bj=1.0):   # two beats a chord: tuba on the beat, banjo answering on the off-beats
    for j, c in enumerate(chs):
        a, f, ch = CH[c]
        for h, q in ((0, a), (1, f)):
            t = t0 + (2 * j + h) * bt; put(tuba(hz(q), bt * .52, .34 * v * tb), t, 1.0, -.05); put(ub(hz(q), bt * .7, .20 * v * tb), t)
            [put(bjo(hz(x) * 2, bt * .4, .20 * v * bj), t + bt * o + .008 * k, 1.0, -.32 + .06 * k) for o in (.5, .75) for k, x in enumerate(ch) if o == .5 or k == 2]
plus = lambda seq, k: [(a, b + k, d) for a, b, d in seq]
cele = lambda seq, t0, bt, v=.2, pan=.1: [put(celesta(hz(a), max(.8, d * bt * 1.8), v), t0 + b * bt, 1.0, pan) for a, b, d in seq]
# ---- the tune, in G: a pickup like a hop onto a step, then off down the line
A1 = [('D5', 0, .25), ('E5', .25, .25), ('D5', .5, .5), ('B4', 1, .75), ('G4', 1.75, .25), ('A4', 2, .5), ('B4', 2.5, .75), ('D5', 3.25, .65)]
A2 = [('E5', 0, .25), ('F#5', .25, .25), ('G5', .5, .5), ('E5', 1, .75), ('C5', 1.75, .25), ('B4', 2, .5), ('A4', 2.5, 1.35)]
A3 = [('D5', 0, .25), ('E5', .25, .25), ('D5', .5, .5), ('B4', 1, .5), ('D5', 1.5, .5), ('C5', 2, .25), ('D5', 2.25, .25), ('C5', 2.5, .5), ('A4', 3, .9)]
A4 = [('B4', 0, .25), ('C5', .25, .25), ('B4', .5, .5), ('A4', 1, .5), ('F#4', 1.5, .5), ('G4', 2, 1.7)]
SLO = [('D5', 0, .5), ('E5', .5, .5), ('D5', 1, 1.0), ('B4', 2, 1.5), ('G4', 3.5, .5), ('A4', 4, 1.0), ('B4', 5, 1.4)]   # the same notes, walking
# 1. forty miles an hour
q = 4.26 / 8; chug(0, 8, q, .12); rag(['G', 'G', 'C', 'D7'], 0, q, 1.0); fids(A1 + plus(A2, 4), 0, q, .23, [-3, -5, -3, -4, -5, -3, -4, -3] + [-4, -2, -5, -3, -5, -4, -3]); tune(harmo, plus([('G4', 0, 1.9), ('D5', 2, 1.8)], 0) + plus([('E5', 0, 1.9), ('C5', 2, 1.8)], 4), 0, .10, q, -.35); put(cymbal(.30, 1.4), 0, 1.0, .2); put(timp(hz('G2'), .5), 0); st(['G2', 'D3', 'B3', 'G4'], 2.13, 2.0, .20, .5, .15, 2300); br([('G4', 4, .45), ('C5', 4.5, .45), ('E5', 5, .95), ('D5', 6, .45), ('C5', 6.5, .45), ('A4', 7, .8)], 0, q, .24, .1, 3000); put(swell_cym(1.1, .26), 1.05)
# 2. without ever buying a ticket
q = 1.98 / 4; [put(pizz(hz(x), vel=.34), 4.26 + q * j, 1.0, -.1) for j, x in enumerate(['G2', 'D3', 'C#3', 'D3'])]; [put(pizz(hz(x), vel=.18), 4.26 + q * (j + .5), 1.0, .2) for j, x in enumerate(['B3', 'B3', 'A#3', 'A3'])]; tune(clar, [('G4', 0, .22), ('A4', .25, .22), ('A#4', .5, .22), ('B4', .75, .5), ('D5', 1.5, .4), ('C#5', 2.0, .4), ('A#4', 2.5, .4)], 4.26, .26, q, .2); wah('F#4', 'F4', 5.62, .40, .22); put(woodblock(.12, 720), 5.40, 1.0, .3); put(vibe(hz('G5'), .8, .12), 5.44, 1.0, .1)
# 3. Owney
q = 2.06 / 4; rag(['C', 'G'], 6.26, q, .62, .8, .7); tune(clar, [('E4', 0, .45), ('G4', .5, .45), ('C5', 1, .7)], 6.26, .20, q, .15); st(['G2', 'D3', 'B3', 'G4'], 7.12, 1.1, .20, .15, .15, 1900); cele([('D6', 0, .3), ('G6', .3, .3), ('B6', .6, 1.0)], 7.14, .5, .20); tune(fiddle, [('D5', 0, .25), ('E5', .25, .25), ('D5', .5, .5), ('B4', 1, .9)], 7.14, .20, q, -.2)
# 4. Albany, 1888
q = 1.9 / 4; chug(8.3, 4, q, .07); rag(['Em', 'A7'], 8.3, q, .95); fids([('G5', 0, .5), ('F#5', .5, .25), ('E5', .75, .5), ('B4', 1.25, .7), ('C#5', 2, .5), ('E5', 2.5, .25), ('G5', 2.75, 1.1)], 8.3, q, .20, -3); put(cymbal(.20, 1.0), 8.3, 1.0, .2); br([('B4', 1.3, .2), ('E5', 1.55, .7)], 8.3, q, .16, .2, 3000)
# 5. nose first
q = 3.46 / 8; [put(pizz(hz(x), vel=.30), 10.22 + q * j, 1.0, -.1) for j, x in enumerate(['G2', 'D3', 'B2', 'D3', 'C3', 'G2', 'D3', 'F#2'])]; [put(pizz(hz(x), vel=.15), 10.22 + q * (j + .5), 1.0, .25) for j, x in enumerate(['B3', 'B3', 'B3', 'B3', 'C4', 'E4', 'C4', 'A3'])]; tune(bassoon, [('G2', .5, .4), ('B2', 1, .4), ('D3', 1.5, .8), ('E3', 2.5, .25), ('D3', 2.75, .25), ('B2', 3, .8), ('C3', 4.5, .4), ('E3', 5, .4), ('G3', 5.5, .8), ('F#3', 6.5, .4), ('A3', 7, .7)], 10.22, .27, q, -.15); cele([('B5', 3.5, .5), ('D6', 7.5, .5)], 10.22, q, .13, .3); st(['C3', 'G3', 'E4'], 11.96, .85, .12, .3, .2, 1500); st(['D3', 'A3', 'C4', 'F#4'], 12.84, .80, .15, .2, .1, 1700)
# 6. he can stay
st(['G2', 'D3', 'B3', 'G4'], 13.66, .72, .24, .06, .15, 1900); st(['C3', 'G3', 'E4', 'C5'], 14.42, .62, .28, .08, .1, 2200); tune(fiddle, [('D5', 0, .25), ('E5', .25, .25), ('D5', .5, .5), ('B4', 1, .5), ('E5', 1.75, .25), ('G5', 2, .95)], 13.70, .24, .43, .15); put(ub(hz('G2'), .6, .36), 13.66); put(ub(hz('C2'), .6, .36), 14.42); hrp(['C5', 'E5', 'G5', 'C6', 'E6'], 14.50, .06, .15)
# 7. obsessed
q = 3.42 / 8; [put(tuba(hz(x), q * .5, .32), 15.12 + q * j) for j, x in enumerate(['D2', 'A1', 'D2', 'G2', 'D2', 'B1', 'C2', 'D2'])]; [put(bjo(hz(x), .2, .16), 15.12 + q * (j + .5) + .008 * k, 1.0, -.3) for j, ch in enumerate((['F#4', 'C5'], ['F#4', 'C5'], ['F#4', 'C5'], ['G4', 'B4'], ['G4', 'B4'], ['G4', 'B4'], ['G4', 'E5'], ['F#4', 'C5'])) for k, x in enumerate(ch)]; tune(clar, [('A4', 0, .4), ('A#4', .5, .4), ('B4', 1, .4), ('C5', 1.5, .4), ('C#5', 1.9, .3), ('D5', 2.3, .6)], 15.12, .22, q, .2); put(slide(420, 840, .32, .10) if 'slide' in globals() else vibe(hz('D6'), .5, .10), 16.02, 1.0, .1); put(cymbal(.24, 1.0), 16.44, 1.0, .3); put(bdrum(.5), 16.44); tune(bassoon, [('G3', 3.2, .4), ('F#3', 3.7, .4), ('E3', 4.2, .4), ('D3', 4.7, .9), ('E3', 6, .4), ('F#3', 6.5, .4), ('A3', 7, .8)], 15.12, .27, q, -.2); cele([('G5', 3.1, .4), ('B5', 3.35, .4), ('D6', 3.6, .9)], 15.12, q, .16)
# 8. all aboard
q = 2.78 / 6; chug(18.52, 3, q, .06); chug(18.52 + 3 * q, 3, q, .11); [put(ub(hz(x), q * .8, .42), 18.52 + q * j) for j, x in enumerate(['G1', 'A1', 'B1', 'C2', 'C#2', 'D2'])]; [put(bjo(hz(x), .16, .17), 18.52 + q * j / 4, 1.0, -.3) for j, x in enumerate(['G4', 'B4', 'D5', 'B4', 'A4', 'C5', 'E5', 'C5', 'B4', 'D5', 'G5', 'D5', 'C5', 'E5', 'G5', 'E5', 'C#5', 'E5', 'G5', 'E5', 'D5', 'F#5', 'A5', 'C6'])]; tune(fiddle, [('D5', 0, .25), ('E5', .25, .25), ('D5', .5, .5), ('B4', 1, .75), ('E5', 2, .25), ('F#5', 2.25, .25), ('G5', 2.5, .5), ('E5', 3, .45), ('G5', 4, .45), ('A5', 5, .9)], 18.52, .20, q, .2); put(timp(hz('D2'), .45), 20.10); put(rev_cymbal(.8, .30), 20.50); [put(tabor(.05 + .012 * j, True, j), 20.84 + .057 * j, 1.0, .15) for j in range(8)]; put(cymbal(.16, .8), 20.10, 1.0, .3)
# 9. the whole country
st(['G2', 'D3', 'B3', 'G4', 'D5'], 21.30, .82, .34, .04, .15, 2500); st(['C3', 'G3', 'E4', 'C5', 'G5'], 22.10, .80, .36, .05, .15, 2700); br([('D4', 0, .25), ('E4', .25, .25), ('D4', .5, .5), ('G4', 1, .95), ('E4', 2, .25), ('G4', 2.25, .25), ('C5', 2.5, 1.4)], 21.30, .40, .34, .1, 3400); put(timp(hz('G2'), .7), 21.30); put(timp(hz('C2') * 2, .6), 22.10); put(cymbal(.40, 2.0), 21.30, 1.0, .2); chug(21.30, 4, .40, .09); hrp(['G4', 'B4', 'D5', 'G5', 'B5', 'D6'], 21.34, .055, .16); put(ub(hz('G1'), .8, .44), 21.30); put(ub(hz('C2'), .8, .44), 22.10)
# 10. in the mail car
q = 1.52 / 4; chug(22.9, 4, q, .10); rag(['D7', 'G'], 22.9, q, .75); tune(harmo, [('A4', 0, .45), ('C5', .5, .45), ('F#5', 1, .7), ('E5', 1.75, .25), ('D5', 2, 1.7)], 22.9, .20, q, .25)
# 11. but it didn't stop there
put(pad(['E2', 'B2', 'G3', 'B3'], 1.3, .8, .2, .3), 24.42, .24); tune(clar, [('B4', 0, .45), ('G4', .5, .45), ('E4', 1, .8)], 24.46, .20, .44, .1); [put(pizz(hz(x), vel=.26), 24.46 + .44 * j, 1.0, -.2) for j, x in enumerate(['E2', 'B2', 'E3'])]; put(rev_cymbal(1.0, .30), 24.80); put(riser(.9, .3, 200, 4000), 24.88, .12)
st(['A2', 'E3', 'C#4', 'A4'], 25.72, .92, .32, .25, .1, 2300); br([('A3', 0, .5), ('C#4', .5, .5), ('E4', 1, .5), ('A4', 1.5, 1.2)], 25.72, .36, .30, .1, 3000); put(timp(hz('A2'), .6), 25.72); put(cymbal(.28, 1.4), 25.72, 1.0, .2)
# 12. all ashore that's going ashore
q = 2.86 / 6; put(cymbal(.30, 1.4), 26.72, 1.0, .2); [put(tabor(v, j % 4 == 0, j), 26.70 + q * j / 4, 1.0, .1) for j, v in enumerate((.22, .06, .10, .06) * 6)]; [put(bdrum(.34), 26.70 + q * 2 * j) for j in range(3)]; rag(['D7', 'G', 'C'], 26.70, q, .9, 1.1, .8); br([('A4', 0, .45), ('D5', .5, .45), ('F#5', 1, .7), ('E5', 1.75, .25), ('D5', 2, .45), ('B4', 2.5, .45), ('G4', 3, .9), ('C5', 4, .45), ('E5', 4.5, .45), ('G5', 5, .9)], 26.70, q, .28, .1, 3300); fids([('F#5', 0, .9), ('A5', 1, .9), ('G5', 2, .9), ('D5', 3, .9), ('E5', 4, .9), ('G5', 5, .9)], 26.70, q, .13)
# 13. open water
st(['D2', 'A2', 'F#3', 'D4', 'A4'], 29.56, .74, .34, .10, .15, 2300); st(['G2', 'D3', 'B3', 'G4', 'D5'], 30.32, .78, .38, .10, .15, 2600); [put(harp(hz(x), 1.0, .18), 29.58 + .096 * k, 1.0, -.4 + .05 * k) for k, x in enumerate(['D3', 'F#3', 'A3', 'D4', 'F#4', 'A4', 'D5', 'A4', 'G3', 'B3', 'D4', 'G4', 'B4', 'D5', 'G5', 'B5'])]; tune(horn, [('A3', 0, .9), ('D4', 1, .9), ('G4', 2, 1.9)], 29.58, .30, .38, -.1); put(swell_cym(1.0, .30), 29.9); put(timp(hz('G2'), .5), 30.32)
# 14. round and round
q = 1.62 / 9; [put(celesta(hz(x), .9, .19), 31.10 + q * k, 1.0, -.3 + .07 * k) for k, x in enumerate(['G5', 'B5', 'D6', 'C6', 'E6', 'G6', 'F#6', 'A6', 'D7'])]; [put(harp(hz(x), 1.0, .22), 31.10 + 3 * q * k, 1.0, -.2) for k, x in enumerate(['G3', 'C4', 'D4'])]; st(['G3', 'B3', 'D4'], 31.10, .50, .13, .05, .1, 1800); st(['G3', 'C4', 'E4'], 31.64, .50, .14, .05, .1, 1800); st(['A3', 'C4', 'F#4'], 32.18, .50, .16, .05, .06, 2000); put(riser(1.2, .25, 400, 5000), 31.4, .08)
# 15. anything to declare?
q = 1.24 / 3; [put(pizz(hz(x), vel=.32), 32.72 + q * j, 1.0, -.1) for j, x in enumerate(['G2', 'E2', 'A2'])]; [put(pizz(hz(x), vel=.17), 32.72 + q * (j + .5), 1.0, .2) for j, x in enumerate(['B3', 'B3', 'C#4'])]; tune(bassoon, [('G3', 0, .4), ('B3', .5, .4), ('E3', 1, .7), ('A3', 2, .3)], 32.72, .27, q, -.15); put(woodblock(.14, 760), 33.52, 1.0, .3)
# 16-19. one tune, four ports: harp, marimba, clarinet, then everyone
chug(33.96, 8, .4475, .08); [(put(cymbal(.12, .7), a, 1.0, .2), put(tuba(hz(b1), .3, .32), a), put(bdrum(.26), a)) for a, b1 in ((34.02, 'G2'), (34.98, 'C2'), (35.63, 'A1'), (36.42, 'D2'))]
[put(harp(hz(x), .9, .30), 34.02 + .235 * b, 1.0, -.1) for x, b, d in A1[:6]]; [put(mar(hz(x) , .32), 34.98 + .21 * b, 1.0, .15) for x, b, d in [('E5', 0, 1), ('G5', .5, 1), ('E5', 1, 1), ('C5', 1.5, 1), ('G5', 2, 1), ('E5', 2.5, 1)]]; tune(clar, [('E5', 0, .4), ('C5', .5, .4), ('A4', 1, .4), ('C5', 1.5, .4), ('E5', 2, .9)], 35.63, .28, .25, -.1)
st(['D3', 'A3', 'F#4', 'C5'], 36.40, 1.05, .28, .05, .1, 2300); br([('A4', 0, .4), ('D5', .5, .4), ('F#5', 1, .5), ('A5', 1.5, 1.4)], 36.44, .36, .24, .1, 3200); [put(vibe(hz(x), .9, .15), 36.44 + .18 * k, 1.0, .3) for k, x in enumerate(['A5', 'D6', 'F#6', 'A6'])]; [put(ub(hz(x), .3, .34), a) for x, a in (('D3', 34.46), ('G2', 35.32), ('E2', 36.02), ('A2', 36.86), ('D2', 37.22))]
# 20. something to remember me by
q = 2.62 / 6; [put(bjo(hz(x), .5, .17), 37.54 + q * j / 2, 1.0, -.25) for j, x in enumerate(['G3', 'D4', 'B4', 'D4', 'E3', 'B3', 'G4', 'B3', 'C4', 'G4', 'E5', 'G4'])]; tune(fiddle, [(a, b, d * .95) for a, b, d in SLO[:6]], 37.54, .19, q, .2); st(['G2', 'D3', 'B3'], 37.54, .8, .14, .2, .2, 1500); st(['E3', 'B3', 'G4'], 38.42, .8, .14, .1, .2, 1500); st(['C3', 'G3', 'E4'], 39.29, .8, .16, .1, .1, 1700); [put(glock(hz(x), 1.0, .07), a, 1.0, p) for x, a, p in (('D6', 38.02, -.3), ('G6', 38.42, .3), ('B5', 39.30, -.3), ('E6', 39.72, .3))]; [put(ub(hz(x), .7, .32), a) for x, a in (('G2', 37.54), ('E2', 38.42), ('C2', 39.29))]
# 21. nine of them, up the scale
[(put(celesta(hz(x), 1.0, .24), a, 1.0, .2 * (-1) ** k), put(mar(hz(y), .22), a, 1.0, -.2 * (-1) ** k)) for k, (x, y, a) in enumerate((('G5', 'G4', 40.2), ('A5', 'A4', 40.45), ('B5', 'B4', 40.72), ('C6', 'C5', 40.98), ('D6', 'D5', 41.3), ('E6', 'E5', 41.52), ('F#6', 'F#5', 41.74), ('G6', 'G5', 42.1), ('A6', 'A5', 42.38)))]; st(['D3', 'A3', 'F#4'], 40.18, 1.1, .15, .2, .15, 1500); st(['D3', 'C4', 'F#4', 'A4'], 41.3, 1.35, .20, .2, .08, 2000); [put(ub(hz(x), .5, .32), 40.2 + .54 * k) for k, x in enumerate(['D2', 'A2', 'C3', 'A2', 'D2'])]; put(rev_cymbal(.7, .22), 42.0)
# 22. sleigh bells in summer
rag(['G'], 42.72, .33, 1.0); put(cymbal(.30, 1.2), 42.72, 1.0, .2); [put(glock(hz(x), .5, .08), 42.76 + .083 * k, 1.0, .3 * (-1) ** k) for k, x in enumerate(['G6', 'B6', 'D7', 'B6'] * 3)]; br([('G4', 0, .25), ('B4', .25, .25), ('D5', .5, .4), ('G5', 1, 1.0)], 42.72, .33, .24, .1, 3200); wah('A4', 'G4', 43.62, .34, .20)
# 23. and down he goes
[put(tuba(hz(x), .34, .46), 44.10 + .33 * j) for j, x in enumerate(['G1', 'D2', 'F#1', 'D2', 'F1'])]; tune(bassoon, [('D3', 0, .3), ('E3', .33, .3), ('D3', .66, .6), ('B2', 1.32, .6), ('G2', 2.0, .3), ('A2', 2.33, .3), ('B2', 2.66, .6), ('A#2', 3.3, .6), ('A2', 4.0, .8)], 44.10, .32, .33 * 1.0, -.15); [put(woodblock(.10, 640), 44.265 + .33 * j, 1.0, .3) for j in range(5)]; tune(bassoon, [('G#2', 0, .3), ('G2', .3, .3), ('F#2', .6, .9)], 45.78, .32, .5, -.1); put(bdrum(.7), 46.40); put(cymbal(.10, .6), 46.40, 1.0, .2); wah('D4', 'A3', 46.62, .50, .26)
# 24. something fit for a dog of his standing
q = 2.6 / 6; put(horn(hz('G3'), 1.6, .24), 47.22, 1.0, -.2); st(['G2', 'D3', 'B3', 'G4'], 47.20, .84, .22, .15, .1, 1800); st(['E3', 'B3', 'G4'], 48.06, .84, .24, .08, .1, 1900); st(['D3', 'A3', 'C4', 'F#4', 'A4'], 48.94, .82, .32, .10, .05, 2400); tune(horn, [('B3', 0, .9), ('D4', 1, .9), ('G4', 2, 1.4), ('F#4', 3.5, .45), ('A4', 4, 1.7)], 47.22, .28, q, -.15); hrp(['G4', 'B4', 'D5', 'E5', 'G5', 'B5', 'D6', 'E6', 'G6'], 48.12, .12, .15); [put(pizz(hz(x), vel=.26), 47.22 + q * j, 1.0, -.1) for j, x in enumerate(['G2', 'D3', 'E2', 'B2', 'D2', 'D3'])]; [put(tabor(.05 + .014 * j, True, j), 49.36 + .054 * j, 1.0, .15) for j in range(8)]; put(rev_cymbal(.7, .28), 49.08)
# 25. the whole band
q = 2.04 / 4; put(cymbal(.44, 2.0), 49.80, 1.0, .2); put(timp(hz('G2'), .7), 49.80); chug(49.80, 4, q, .13); rag(['G', 'C'], 49.80, q, 1.15); br([(a, b, d) for a, b, d in A1], 49.80, q, .34, .1, 3500); fids(A1, 49.80, q, .24, [-3, -5, -3, -4, -5, -3, -4, -3]); st(['G2', 'D3', 'B3', 'G4', 'D5'], 49.80, 1.0, .28, .03, .1, 2500); st(['C3', 'G3', 'E4', 'C5'], 50.82, .98, .30, .04, .1, 2500); [put(bdrum(.4), 49.80 + q * j) for j in range(4)]; [put(glock(hz(x), .7, .06), 49.80 + q * b, 1.0, .35) for x, b in (('G6', 0), ('D6', 1), ('G6', 2), ('B6', 3))]
# 26. hold it ... and the picture, with the tune on somebody's phonograph
put(tremolo(['D3', 'A3', 'C4', 'F#4'], .95, .24, 12, 1900, .3, .05), 51.86); [put(tabor(.04 + .009 * j, True, j), 51.90 + .055 * j, 1.0, .15) for j in range(17)]; put(pizz(hz('D3'), vel=.3), 51.86)
_g = np.zeros(int(1.02 * SR))
def _pg(x, a): i = int(a * SR); m = min(len(x), len(_g) - i); _g[i:i + m] += x[:m]
q = .25; [_pg(clar(hz(a), d * q * .94, .5), b * q) for a, b, d in A4]; [_pg(bjo(hz(x), .2, .5) * .5, k * q) for k, x in enumerate(['G3', 'B3', 'D3', 'A3'])]
def gramo(x): n = len(x); r = np.random.default_rng(5); y = filt(x, 420, 2700, 2); c = np.zeros(n); c[r.integers(0, n, int(n / SR * 26))] = r.uniform(.2, 1, int(n / SR * 26)); return norm(y) + .10 * filt(c, 900, 6000) / (np.abs(filt(c, 900, 6000)).max() + 1e-9) + .012 * filt(r.standard_normal(n), 1500, 6000)
put(gramo(_g) * np.interp(np.arange(len(_g)), [0, .05 * SR, .9 * SR, 1.02 * SR], [0, 1, 1, 0]) * .28, 52.96, 1.0, 0)
# 27. quiet, please
q = 3.7 / 8; put(pad(['C2', 'G2', 'E3', 'B3'], 1.7, .8, .3, .5), 53.86, .24); put(pad(['G2', 'D3', 'B3'], 1.9, .8, .3, .5), 55.70, .24); cele(SLO, 53.94, q, .19, .1); [put(harp(hz(x), 1.4, .15), 53.94 + q * k, 1.0, -.3 + .08 * k) for k, x in enumerate(['C3', 'G3', 'E4', 'G4', 'G3', 'D4', 'B4', 'D4'])]; put(ub(hz('C2'), 1.0, .30), 53.90); put(ub(hz('G1'), 1.0, .30), 55.74); tune(horn, [('E4', 0, 1.9), ('D4', 2.2, 1.6)], 55.0, .14, .8, -.3)
# 28. the train goes on without us
put(pad(['A2', 'E3', 'C4', 'G4'], 1.0, .8, .25, .4), 57.55, .24); put(pad(['D3', 'A3', 'C4', 'F#4'], 1.1, .8, .2, .3), 58.45, .24); tune(clar, [('E5', 0, .45), ('F#5', .5, .45), ('G5', 1, .9), ('E5', 2, .45), ('C5', 2.5, .45), ('B4', 3, .5), ('A4', 3.5, .9)], 57.62, .22, .46, .1); put(ub(hz('A1'), .8, .34), 57.58); put(ub(hz('D2'), .8, .36), 58.50)
q = .40; fids(A4, 59.50, q, .20, [-3, -4, -3, -4, -4, -8]); chug(59.50, 4, q, .05); rag(['D7'], 58.70, q, .55); put(tuba(hz('G1'), .5, .34), 60.30); put(ub(hz('G1'), .8, .42), 60.30); st(['G2', 'D3', 'B3', 'G4'], 60.28, .5, .24, .05, .3, 2000); hrp(['G4', 'B4', 'D5', 'G5', 'B5'], 60.32, .05, .15); [put(bjo(hz(x), .5, .18), 60.30 + .012 * k, 1.0, -.2) for k, x in enumerate(['G4', 'B4', 'D5', 'G5'])]; put(glock(hz('G6'), 1.0, .07), 60.58, 1.0, .2)
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.0), (59.4, 1.0), (59.7, 1.35), (60.7, 1.35), (61.14, 0.0), (61.2, 0.0)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
OUT = [(-0.3, 4.26, 1), (6.24, 10.2, 1), (21.3, 22.9, 1), (24.42, 31.1, 1), (33.96, 38.86, 1), (42.7, 44.04, 1), (49.8, 53.86, 1)]; bed(air(70, 650), OUT, 0.0050, -0.35); bed(air(90, 1400), OUT, 0.0036, 0.35)   # open air
INS = [(4.26, 6.24, 1), (10.2, 21.3, 1), (22.9, 24.42, 1), (31.1, 33.96, 1), (38.86, 42.7, 1), (44.04, 49.8, 1), (53.86, 61.0, 1)]; bed(air(60, 420), INS, 0.0050, 0.1); bed(room(DUR, 34)[:N], INS, 0.0036, -0.2)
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
music_g = 10 ** ((v_db - 10.5 - m_db) / 20)
fx.y *= 2.5; amb *= 4.2
mix = np.stack([voice, voice]) * 0.95 + music * music_g * (1 - 0.38 * duckv) + fx.y * (1 - 0.42 * duckv) + amb * (1 - 0.25 * duckv)
fo = int(1.0 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')


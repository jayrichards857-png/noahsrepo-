# ================= BROCK v. BROCK: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, in D Dorian, a scale that reads the same upside down. The plaintiff is a clarinet on the left. The defendant is a
# bassoon on the right, playing exactly the same tune turned upside down around the note D. When both play at once, the tune argues with itself.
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

def chirp_siren(d, vel=1.0, f0=620, f1=1250, rate=3.2):   # a 1990s patrol car's yelp, heard from across the lot
    n = int(d * SR); t = tt(n); f = f0 + (f1 - f0) * (.5 - .5 * np.cos(2 * np.pi * rate * t)) ; ph = np.cumsum(f) / SR; x = 2 * (ph % 1) - 1; return vel * norm(filt(x, 500, 3200))
def gulp(vel=1.0, seed=3): n = int(.16 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(240 + 260 * (t / .16) ** 2) / SR) * np.sin(np.pi * t / .16) ** 2 + .1 * filt(np.random.default_rng(seed).standard_normal(n), 300, 1800) * np.sin(np.pi * t / .16))
def buzzn(d, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm(filt(np.sign(np.sin(2 * np.pi * 120 * t)) * (.8 + .2 * np.sin(2 * np.pi * 7.3 * t)), 200, 2400))   # a neon sign
def tube(d, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 120 * t) + .5 * np.sin(2 * np.pi * 240 * t) + .22 * np.sin(2 * np.pi * 360 * t))   # fluorescent ballast
def bars(vel=1.0, seed=6):   # a steel barred door sliding, riding on its rollers
    r = np.random.default_rng(seed); n = int(.68 * SR); t = tt(n); x = .8 * filt(r.standard_normal(n), 120, 900) * (.6 + .4 * np.abs(np.sin(2 * np.pi * 13 * t))) + .35 * filt(r.standard_normal(n), 1500, 4200) * np.abs(np.sin(2 * np.pi * 9 * t)) ** 4; return vel * norm(x) * np.interp(t, [0, .1, .6, .68], [0, .6, 1, .7])
def clang(vel=1.0, seed=8):   # ... and home: a flat, ringing slam and the bolt
    r = np.random.default_rng(seed); n = int(1.5 * SR); t = tt(n); x = sum(a * np.sin(2 * np.pi * f * t + f) * np.exp(-t * d) for f, a, d in ((118, 1, 7), (263, .7, 5), (411, .55, 5.5), (688, .4, 6), (1130, .3, 8), (1870, .18, 11))) + 1.1 * filt(r.standard_normal(n), 80, 3800) * np.exp(-t * 38); i = int(.13 * SR); m = n - i; x[i:] += .45 * filt(r.standard_normal(m), 900, 5200) * np.exp(-t[:m] * 70); return vel * norm(x) * np.minimum(1, t / .0015)
def chain(d, vel=1.0, seed=5):   # chain-link mesh being shaken or rolled
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n)
    for k in range(int(d * 60)):
        i = int(r.uniform(0, d - .05) * SR); m = min(int(.05 * SR), n - i); tm = tt(m); x[i:i + m] += r.uniform(.2, 1) * np.sin(2 * np.pi * r.uniform(2200, 5600) * tm) * np.exp(-tm * 120)
    return vel * norm(x + .25 * filt(r.standard_normal(n), 900, 4500))
def riffle(d, vel=1.0, seed=4, rate=46):   # a thumb run down a stack of banknotes
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n)
    for k in range(int(d * rate)): i = int(k / rate * SR); m = min(int(.018 * SR), n - i); x[i:i + m] += r.uniform(.6, 1) * filt(r.standard_normal(int(.018 * SR)), 1200, 7500)[:m] * np.exp(-tt(m) * 190)
    return vel * norm(x)
def till(vel=1.0):   # an old cash register: two bells and the drawer
    x = np.zeros(int(1.2 * SR)); a = ding(1.0, 2637, 1.0); b = ding(1.0, 3136, 1.0); c = clack(1.0, 5); x[:len(c)] += .5 * c; i = int(.05 * SR); x[i:i + len(a)] += a; i = int(.13 * SR); x[i:i + len(b)] += .8 * b; return vel * norm(x)
def click2(vel=1.0, seed=3): return clack(vel, seed)[:int(.12 * SR)] * seg(int(.12 * SR), .0005, .05)
shoe = lambda t0, t1, dt, vol, seed=1, pan=0.0, f=2200, stop=None: [fx.add(low(soft(1.0, seed + j), f), t0 + dt * j, vol * (.8 + .4 * hsh(j, seed)), pan + .06 * (-1) ** j) for j in range(int((t1 - t0) / dt) + 1)]
yard = lambda t0, d, vol, seed: (fx.add(fade(low(walla(d, seed), 1600), .15, .2), t0, vol, -.4), [fx.add(low(thud(1.0, seed + j, 150), 1300), t0 + .28 + .47 * j, vol * 1.6, -.5) for j in range(int((d - .3) / .47))])
hallw = lambda t0, d, vol, seed: (fx.add(fade(low(walla(d, seed), 1300), .15, .25), t0, vol, .3), fx.add(fade(low(crowd(d, 1.0, seed + 1, .4), 900), .2, .3), t0, vol * .35, -.5))
# 1. one man at two tables
fx.add(shaped(whoosh(.5, 1.0), [(0, .2), (.18, 1), (.5, 0)]), 0.0, .036, 0); hallw(0.0, 3.3, .016, 11); [fx.add(silk(.2, 1.0, 20 + j), a, .018, p) for j, (a, p) in enumerate(((.10, -.4), (.14, .4), (.72, -.4), (1.20, .4)))]; fx.add(scribble(.22, 1.0, 4), .66, .008, .1)
# 2. finger to finger
fx.add(shaped(whoosh(.4, 1.0), [(0, .1), (.15, 1), (.4, 0)]), 1.92, .030, .2); [fx.add(silk(.16, 1.0, 30 + j), a, .020, p) for j, (a, p) in enumerate(((2.02, -.3), (2.30, .3), (2.62, -.3), (2.92, .3)))]; fx.add(low(creak(.2, 1.0, 230, 5), 1500), 2.5, .012, .2)
# 3. the judge looks from one to the other
fx.add(low(creak(.26, 1.0, 190, 6), 1400), 3.34, .020, -.3); fx.add(low(creak(.26, 1.0, 215, 7), 1400), 3.98, .020, .3); fx.add(silk(.2, 1.0, 33), 3.32, .012, 0); fx.add(silk(.2, 1.0, 34), 3.98, .012, 0); fx.add(fade(low(walla(1.3, 14), 1400), .05, .25), 3.3, .014, .2)
# 4-5. Chesapeake, Virginia
fx.add(fade(wind(4.8, 1.0, 14, 420), .15, .3), 4.6, .026, 0); yard(4.62, 4.6, .012, 21); fx.add(lark(1.0, 1.4, 6), 4.95, .007, -.5); fx.add(lark(1.0, 1.2, 9), 7.5, .006, .5); fx.add(chain(.5, 1.0, 3), 5.6, .006, .2)
[fx.add(low(soft(1.0, 40 + j), 1900), a - .01, .036 * (.8 + .4 * hsh(j, 40)), .06 * (-1) ** j) for j, a in enumerate([6.401, 6.734, 7.067, 7.4, 7.733, 8.066, 8.399, 8.732, 9.065])]; fx.add(paper(1.0, .2), 6.5, .010, 0)
# 6-7. seven pages, by hand
fx.add(fade(tube(6.9, 1.0), .1, .1), 9.36, .0035, .2); hallw(9.38, 4.7, .010, 31); fx.add(low(creak(.25, 1.0, 180, 8), 1400), 9.62, .014, 0); [fx.add(paper(1.0, .22), a, .014, p) for a, p in ((10.3, -.2), (11.34, .2))]
[fx.add(scribble(.17 + .1 * hsh(j, 3), 1.0, 60 + j), 11.66 + .205 * j, .030 * (.7 + .5 * hsh(j, 5)), -.1 + .03 * j) for j in range(11)]; fx.add(low(tap(1.0), 2200), 13.93, .034, .2)
# 8. himself, in the mirror
_n = int(3.0 * SR); fx.add(fade(low(room(3.0, 8)[:_n], 900), .1, .2), 14.1, .006, 0); [fx.add(gulp(1.0, 5 + j) * .6 + 0, a, .018, .4) for j, a in enumerate((14.62, 15.40, 16.22, 16.86))]; fx.add(silk(.18, 1.0, 41), 14.28, .024, .1); fx.add(silk(.18, 1.0, 42), 15.60, .024, .1); fx.add(low(tap(1.0), 1800), 15.74, .012, 0)
# 9. the night of July 1, 1993
fx.add(fade(low(walla(1.85, 51), 2200), .06, .12), 17.1, .024, .2); [fx.add(clink(1.0, 9 + j), a, v, p) for j, (a, v, p) in enumerate(((17.24, .012, -.5), (17.52, .010, .5), (18.06, .008, -.6)))]; fx.add(low(clack(1.0, 7), 3600), 17.40, .016, .6); fx.add(low(tkk(1.0, 1900, 4), 3600), 17.47, .020, .6); fx.add(silk(.16, 1.0, 43), 17.78, .014, .1); fx.add(gulp(1.0, 2), 18.30, .050, .1); fx.add(gulp(1.0, 4), 18.52, .044, .1)
# 10. arrested
fx.add(fade(chirp_siren(1.42, 1.0), .02, .12), 18.9, .016, -.35); fx.add(fade(crickets(1.4, 1.0, 2), .05, .1), 18.9, .007, .5); shoe(18.98, 20.2, .27, .036, 70, .2, 1900); fx.add(jingle(1.0, 4), 19.02, .018, .2); fx.add(jingle(1.0, 6), 19.72, .014, .2); fx.add(fade(filt(np.random.default_rng(6).standard_normal(int(.42 * SR)), 500, 3000), .01, .05) * .3, 19.36, .008, -.4); fx.add(buzzn(1.4, 1.0), 18.9, .0022, -.5)
# 11. behind bars
fx.add(bars(1.0), 20.74, .052, .2); fx.add(clang(1.0), 21.40, .170, 0); fx.add(boom(1.3, 1.0), 21.40, .060, 0); fx.add(low(rattle(.3, 1.0, 7), 2600), 21.46, .014, .3); [fx.add(low(tap(1.0), 1500), a, .022, p) for a, p in ((21.76, -.2), (21.80, .2))]; fx.add(jingle(1.0, 9), 21.96, .014, .5); shoe(20.4, 21.2, .36, .022, 80, 0, 1500)
# 12. it gets stranger
fx.add(fade(tube(2.6, 1.0), .1, .1), 22.2, .003, .2); typer(22.3, 24.4, 5, .007, -.6); fx.add(silk(.2, 1.0, 45), 22.9, .012, 0); fx.add(paper(1.0, .2), 23.7, .010, .5); fx.add(silk(.2, 1.0, 46), 23.92, .012, .1)
# 13. somebody else should pay
hallw(24.8, 3.1, .013, 61); fx.add(shaped(whoosh(.4, 1.0), [(0, .1), (.2, 1), (.4, 0)]), 25.04, .036, 0); [fx.add(silk(.2, 1.0, 50 + j), 25.1 + .06 * j, .022, .4 * (-1) ** j) for j in range(2)]; fx.add(gasp(12), 25.42, .026, 0); fx.add(riffle(2.0, 1.0, 4, 30), 25.78, .020, -.3); fx.add(till(1.0), 27.80, .034, -.2); fx.add(low(rattle(.18, 1.0, 5), 1800), 26.5, .012, 0)
# 14. nothing in them
fx.add(fade(tube(2.7, 1.0), .1, .1), 27.9, .003, .2); hallw(27.92, 2.6, .008, 71); fx.add(popx(1.0, 300), 28.44, .040, -.2); fx.add(popx(1.0, 340), 28.56, .040, .2); [fx.add(silk(.22, 1.0, 55 + j), a, .022, 0) for j, a in enumerate((28.0, 28.36, 28.94))]; fx.add(low(clink(1.0, 5), 3800), 29.02, .008, .3)
# 15. his left hand owes his right hand
fx.add(fade(low(room(1.45, 9), 900), .1, .2), 30.55, .006, 0); [fx.add(gulp(1.0, 15 + j) * .6, a, .016, .4) for j, a in enumerate((30.78, 31.62))]; fx.add(silk(.2, 1.0, 58), 30.62, .024, 0); fx.add(riffle(.42, 1.0, 9, 40), 31.0, .012, .1); fx.add(tap(1.0), 31.46, .020, 0)
# 16. twenty-three years, in a second and a half
fx.add(chain(.35, 1.0, 11), 32.02, .024, 0); fx.add(fade(wind(1.6, 1.0, 17, 520), .1, .15), 31.98, .030, 0); [fx.add(tkk(1.0, 1500 if j % 2 else 1180, 90 + j), 32.05 + 1.34 * (j / 23) ** .92, .020, .3 * (-1) ** j) for j in range(23)]
# 17. out
fx.add(shaped(chain(.82, 1.0, 13), [(0, .4), (.4, 1), (.82, .3)]), 33.26, .040, .2); fx.add(fade(low(wheels(.8, 1.0, 8), 900), .05, .1), 33.26, .034, .2); fx.add(low(slam(1.0), 1800), 34.0, .034, -.3); fx.add(fade(low(wheels(1.55, 1.0, 14), 1200), .05, .08), 33.5, .034, 0); fx.add(low(rattle(1.4, 1.0, 6), 3000), 33.55, .010, 0); [fx.add(low(soft(1.0, 100 + j), 1900), a - .01, .026 * (.8 + .4 * hsh(j, 100)), .06 * (-1) ** j) for j, a in enumerate([33.476, 33.703, 33.93, 34.157, 34.384, 34.611, 34.838])]; fx.add(thud(1.0, 9, 110), 35.04, .070, 0); fx.add(riffle(.3, 1.0, 12, 60), 35.12, .026, .1); fx.add(tap(1.0), 35.30, .034, .1); fx.add(till(1.0), 35.40, .020, .2); fx.add(lark(1.0, 1.3, 14), 34.3, .007, -.5); fx.add(fade(low(crowd(.8, 1.0, 9, .4), 900), .2, .3), 34.6, .004, .4)
# 18. chambers
[fx.add(tkk(1.0, 1300 if j % 2 else 1050, 120 + j), 36.1 + .5 * j, .012, -.5) for j in range(4)]; fx.add(paper(1.0, .22), 36.3, .020, 0); fx.add(low(creak(.25, 1.0, 190, 16), 1400), 36.92, .018, .1); fx.add(silk(.16, 1.0, 61), 37.24, .012, -.1); fx.add(silk(.16, 1.0, 62), 37.62, .012, .1)
# 19. dismissed
fx.add(silk(.3, 1.0, 63), 38.2, .018, .2); fx.add(stampx(1.0), 38.78, .190, 0); fx.add(boom(1.3, 1.0), 38.78, .070, 0); fx.add(low(rattle(.2, 1.0, 5), 1800), 38.80, .016, .2); fx.add(squelch(.12, 1.0), 38.93, .012, 0); fx.add(silk(.25, 1.0, 64), 39.05, .012, .2); [fx.add(tkk(1.0, 1300 if j % 2 else 1050, 130 + j), 39.4 + .5 * j, .009, -.5) for j in range(2)]
# 20. mail call
fx.add(fade(tube(2.9, 1.0), .1, .1), 40.42, .003, .2); hallw(40.44, 2.8, .010, 81); fx.add(silk(.2, 1.0, 65), 40.55, .016, -.2); fx.add(paper(1.0, .2), 41.30, .030, 0); fx.add(rip(1.0, 6), 41.80, .020, .1); fx.add(paper(1.0, .3), 41.98, .034, .1); fx.add(paper(1.0, .16), 42.66, .012, .1)
# 21. one folder among hundreds
fx.add(shaped(whoosh(.8, 1.0), [(0, .3), (.4, .8), (.8, 0)]), 43.3, .026, .2); [fx.add(low(tkk(1.0, 900 + 40 * j, 30 + j), 2600), 43.36 + .075 * j, .012, .5 - .1 * j) for j in range(10)]; fx.add(low(scrape(.42, 1.0, 21), 3200), 44.02, .030, -.1); fx.add(paper(1.0, .3), 44.50, .034, 0); fx.add(low(tap(1.0), 1700), 45.04, .044, 0)
# 22. in all the papers
fx.add(fade(traffic(3.0, 1.0), .06, .2), 45.6, .030, .3); fx.add(fade(low(walla(2.9, 91), 1900), .06, .2), 45.62, .014, -.3); [fx.add(paper(1.0, .22), a, v, p) for a, v, p in ((45.7, .028, -.3), (46.62, .030, .3), (47.6, .014, -.3))]; fx.add(shaped(passby(1.8, 1.0), [(0, 1), (1.8, 1)]), 46.4, .022, .1); fx.add(horn2(.14, 415, 1.0), 46.95, .008, .6); fx.add(giggle(1.0, 40, 330), 47.86, .010, -.3); shoe(45.8, 48.3, .42, .012, 140, .5, 1700)
# 23. on the courthouse steps
fx.add(fade(traffic(2.8, 1.0, 5), .06, .2), 48.55, .020, -.2); fx.add(flap(.5, 1.0, 16), 49.3, .010, .5); fx.add(silk(.2, 1.0, 71), 48.98, .014, 0); fx.add(silk(.2, 1.0, 72), 49.95, .014, 0); [fx.add(coo(1.0, 5 + j, 300), a, .006, .6) for j, a in enumerate((49.1, 50.4))]
# 24-25. Brock v. Brock v. Virginia
hallw(51.3, 4.3, .015, 101); fx.add(shaped(whoosh(.4, 1.0), [(0, .1), (.15, 1), (.4, 0)]), 51.28, .030, -.2); [fx.add(silk(.16, 1.0, 80 + j), a, .020, p) for j, (a, p) in enumerate(((51.5, -.3), (51.86, .3), (52.3, -.3), (52.8, .3), (53.36, -.3), (53.42, .3)))]; fx.add(gasp(17), 53.72, .018, 0); fx.add(silk(.22, 1.0, 88), 55.06, .024, -.3); fx.add(silk(.22, 1.0, 89), 55.10, .024, .3); fx.add(shaped(whoosh(.2, 1.0), [(0, .1), (.15, 1), (.2, .3)]), 55.33, .030, .2)
fx.add(gavel(1.0), 55.52, .260, .05); fx.add(boom(1.4, 1.0), 55.52, .060, 0); fx.add(fade(low(walla(1.2, 111), 1500), .1, .4), 55.7, .012, 0); fx.add(silk(.2, 1.0, 91), 55.60, .018, 0); fx.add(silk(.2, 1.0, 92), 56.32, .018, 0)
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.0), (56.7, 1.0), (57.3, 0.3), (57.4, 0.0)]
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

_NN = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
midi = lambda q: _NN.index(q[:-1]) + 12 * (int(q[-1]) + 1)
name = lambda m: _NN[m % 12] + str(m // 12 - 1)
inv = lambda seq, ax='D4', sh=0: [(name(2 * midi(ax) - midi(a) + sh), b, d) for a, b, d in seq]   # the same tune upside down
def snr(vel=1.0, seed=1, d=.16): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(.8 * filt(r.standard_normal(n), 900, 8500) * np.exp(-t * 26) + .7 * np.sin(2 * np.pi * np.cumsum(205 * (1 + .4 * np.exp(-t * 60))) / SR) * np.exp(-t * 34))
def sroll(t0, t1, v0, v1, pan=.1): N_ = int((t1 - t0) * 24); [put(snr(v0 + (v1 - v0) * (j / N_) ** 1.5, 40 + j, .10), t0 + j / 24, 1.0, pan) for j in range(N_)]
def harmo(f, d, v=.2, bend=0.0):   # a blues harp: two reeds beating, a hand opening and closing over it
    n = int((d + .08) * SR); t = tt(n); fr = f * 2 ** (-bend * np.exp(-t / .10) / 12); x = sum((2 * ((np.cumsum(fr * k) / SR) % 1) - 1) for k in (1, 1.004)); w = .5 + .5 * np.sin(2 * np.pi * 5.2 * t); return v * norm(.7 * filt(x, 300, 1500, 2) + (.25 + .5 * w) * filt(x, 1500, 4200, 2)) * np.minimum(1, t / .025) * np.clip((d + .08 - t) / .08, 0, 1)
hm = lambda seq, t0, bt, v=.2, pan=-.2, bend=1.0: [put(harmo(hz(a), d * bt, v, bend if k % 2 == 0 else 0.0), t0 + b * bt, 1.0, pan) for k, (a, b, d) in enumerate(seq)]
cele = lambda seq, t0, bt, v=.2, pan=.1: [put(celesta(hz(a), max(.8, d * bt * 1.8), v), t0 + b * bt, 1.0, pan) for a, b, d in seq]
plain = lambda seq, t0, bt, v=.24: tune(clar, seq, t0, v, bt, -.34)        # the plaintiff
defen = lambda seq, t0, bt, v=.30: tune(bassoon, seq, t0, v, bt, .34)      # the defendant
def oom(t0, n, bt, v=.34, R=('D2', 'A1', 'D2', 'A1', 'G2', 'D2', 'A1', 'A1'), C=(('F3', 'A3'), ('F3', 'A3'), ('F3', 'A3'), ('F3', 'A3'), ('G3', 'B3'), ('G3', 'B3'), ('G3', 'C#4'), ('E3', 'G3')), off=.17, br_=.07):   # a tiptoeing bass, plucked chords on the off-beat, brushes
    for k in range(n): put(ub(hz(R[k % len(R)]), bt * .8, v), t0 + bt * k); [put(pizz(hz(x), vel=off), t0 + bt * (k + .5), 1.0, .2) for x in C[k % len(C)]]; put(brush(br_), t0 + bt * (k + .5), 1.0, .1)
T1 = [('D4', 0, .45), ('F4', .5, .45), ('A4', 1, .45), ('G4', 1.5, .22), ('F4', 1.75, .22), ('E4', 2, .45), ('G4', 2.5, .45), ('F4', 3, .9)]      # the claim
T2 = [('D4', 0, .45), ('F4', .5, .45), ('A4', 1, .45), ('C5', 1.5, .45), ('B4', 2, .22), ('A4', 2.25, .22), ('G4', 2.5, .45), ('A4', 3, .95)]
HD = [('D4', 0, .45), ('F4', .5, .45), ('A4', 1, .45), ('G4', 1.5, .45)]
up8 = lambda seq: tr(seq, 1)
# 1. the claim ... and the answer
q = .485; put(timp(hz('D2'), .8), 0); put(cymbal(.22, 1.4), 0, 1.0, .2); oom(0, 4, q, .40); plain(up8(HD), 0.0, q, .30); defen(inv(HD, 'D4', -12), 2 * q, q, .40)
# 2. both at once: the tune argues with itself
q = 1.26 / 4; plain(up8(T1), 1.94, q, .28); defen(inv(T1, 'D4', -12), 1.94, q, .38); [put(pizz(hz(x), vel=.30), 1.94 + q * j, 1.0, -.1) for j, x in enumerate(['D2', 'G2', 'A2', 'C#3'])]; sroll(2.5, 3.18, .02, .14); put(timp(hz('D2'), .5), 1.94)
# 3. the judge: left ... right ... five million
put(pizz(hz('D2'), vel=.40), 3.22); tune(clar, [('A4', 0, .10), ('B4', .11, .10), ('C5', .22, .10), ('D5', .33, .20)], 3.30, .24, 1.0, -.3); tune(bassoon, [('G3', 0, .10), ('F3', .11, .10), ('E3', .22, .10), ('D3', .33, .24)], 3.94, .34, 1.0, .3); put(pizz(hz('A1'), vel=.40), 3.94); put(tremolo(['D3', 'G#3', 'B3'], .62, .16, 11, 1700, .1, .05), 3.96)
# 4-5. a prison in the Virginia pines
put(pad(['D2', 'A2', 'F3', 'B3'], 1.5, .8, .2, .3), 4.6, .30); hm([('A4', 0, .9), ('F4', 1, .45), ('G4', 1.5, .45), ('D4', 2, 1.6)], 4.68, .40, .24); put(ub(hz('D2'), .9, .40), 4.62); put(rev_cymbal(.7, .16), 5.42)
q = 3.25 / 6; oom(6.1, 6, q, .42, R=('D2', 'F2', 'G2', 'G#2', 'A2', 'C3')); stl([('D4', 0, .5), ('F4', .5, .45), ('G4', 1, .3), ('G#4', 1.33, .3), ('A4', 1.66, .9), ('C5', 3, .45), ('A4', 3.5, .45), ('G4', 4, .45), ('F4', 4.5, .4), ('D4', 5, .9)], 6.1, q, .30, .2)
# 6. he has an idea
q = 2.27 / 4; oom(9.35, 4, q, .32, off=.13, br_=.05); plain(T1, 9.35, q, .24)
# 7. plaintiff: ... defendant: ...
q = 2.46 / 16; [put(pizz(hz(x), vel=.17 + (.07 if j % 4 == 0 else 0)), 11.62 + q * j, 1.0, .1) for j, x in enumerate(['D3', 'A3', 'F3', 'A3'] * 2 + ['G3', 'B3', 'D4', 'B3'] + ['A2', 'E3', 'G3', 'C#4'])]; plain(up8([('D4', 0, .22), ('F4', .25, .22), ('A4', .5, .22), ('G4', .75, .22), ('F4', 1, .7)]), 11.68, .62, .22); defen([('D3', 0, .22), ('B2', .25, .22), ('G2', .5, .22), ('A2', .75, .22), ('B2', 1, .9)], 12.90, .62, .36); put(ub(hz('D2'), .7, .36), 11.62); put(ub(hz('G2'), .7, .34), 12.85); put(timp(hz('A1'), .4), 13.93)
# 8. the mirror: the same tune, right way up and upside down, in step
q = 3.02 / 6; put(pad(['D2', 'A2', 'E3'], 2.9, .7, .2, .4), 14.08, .26); M8 = [('D5', 0, .9), ('F5', 1, .45), ('G5', 1.5, .45), ('A5', 2, .9), ('F5', 3, .45), ('E5', 3.5, .45), ('G5', 4, .9), ('F5', 5, .9)]
[put(vibe(hz(a), 1.3, .17), 14.08 + b * q, 1.0, -.45) for a, b, d in M8]; [put(vibe(hz(a), 1.5, .20), 14.08 + b * q, 1.0, .45) for a, b, d in inv(M8, 'D5', -12)]; plain([(a, b, d) for a, b, d in tr(M8, -1)], 14.08, q, .17); defen(inv(M8, 'D5', -24), 14.08, q, .24); [put(pizz(hz('D2'), vel=.30), a) for a in (14.30, 15.62)]; put(tremolo(['D3', 'G#3', 'B3'], .85, .16, 10, 1600, .4, .06), 16.24)
# 9. a jukebox, one July night
q = 1.8 / 6; [put(ub(hz(x), q * .8, .40), 17.1 + q * j) for j, x in enumerate(['G2', 'D2', 'G2', 'D2', 'C2', 'D2'])]; [put(pizz(hz(x), vel=.20), 17.1 + q * (j + .5), 1.0, .2) for j in range(6) for x in (('B3', 'D4', 'G4'), ('B3', 'D4', 'G4'), ('B3', 'D4', 'G4'), ('B3', 'D4', 'G4'), ('C4', 'E4', 'G4'), ('C4', 'F#4', 'A4'))[j]]; [put(brush(.10), 17.1 + q * (j + .5)) for j in range(6)]; stl([('D5', 0, .45), ('E5', .5, .3), ('G5', .85, .9), ('E5', 2, .45), ('D5', 2.5, .45), ('B4', 3, .9), ('C5', 4, .45), ('A4', 4.5, .45), ('G4', 5, .9)], 17.1, q, .30, .2, .06)
# 10. blue lights
put(timp(hz('D2'), .9), 18.9); put(boom(1.4, 1.0), 18.9, .26); q = 1.4 / 8; [put(strings([hz(x)], q * 1.05, .26 if j % 2 == 0 else .18, .012, .05, 1900), 18.9 + q * j, 1.0, -.15) for j, x in enumerate(['D2', 'D#2', 'D2', 'D#2', 'F2', 'E2', 'D#2', 'C#2'])]; put(tremolo(['D3', 'G#3', 'D#4'], 1.35, .24, 12, 1800, .1, .06), 18.92); sroll(19.4, 20.28, .02, .10); defen([('D3', 0, .3), ('C#3', .35, .3), ('C3', .7, .5)], 18.98, 1.0, .30)
# 11. and that was that
put(tremolo(['A2', 'D#3', 'A3'], 1.06, .22, 9, 1500, .2, .04), 20.32); put(riser(.9, .3, 90, 2200), 20.48, .14); put(timp(hz('D2'), 1.0, 2.2), 21.40); st(['D2', 'A2', 'D3', 'F3'], 21.40, .7, .40, .012, .25, 2100); br([('D2', 0, .6)], 21.40, 1.0, .36, -.2, 1500); hm([('F4', 0, .22), ('D4', .28, .40)], 21.66, 1.0, .20, .2)
# 12. it gets stranger
q = 2.6 / 5; oom(22.2, 5, q, .36, R=('D2', 'F2', 'G2', 'G#2', 'A2'), C=(('F3', 'A3'), ('F3', 'A3'), ('G3', 'B3'), ('G#3', 'B3'), ('G3', 'C#4'))); plain(up8([('A3', 0, .2), ('B3', .25, .2), ('C4', .5, .45), ('B3', 1, .45), ('C4', 1.5, .2), ('D4', 1.75, .2), ('F4', 2, .8), ('G#4', 3.1, .45), ('A4', 3.7, 1.0)]), 22.2, q, .22); put(rev_cymbal(.7, .20), 24.08)
# 13. up, and up, and up, to five million
put(timp(hz('D2'), .7), 24.8); plain(up8(HD), 24.8, .13, .26); defen(inv(HD, 'D4', -12), 24.8, .13, .36); put(pizz(hz('D2'), vel=.40), 25.42); q = 2.1 / 12
for j in range(12): r = midi('D2') + j; [put(strings([hz(name(r + k))], q * 1.02, (.13 + .011 * j) * g, .012, .05, 1500 + 90 * j), 25.75 + q * j, 1.0, -.2 + .2 * i) for i, (k, g) in enumerate(((0, 1.2), (12, .8), (15, .7)))]; put(pizz(hz(name(r + 24)), vel=.16 + .012 * j), 25.75 + q * j, 1.0, .25)
sroll(26.6, 27.84, .02, .14); br([('A3', 0, .5), ('C#4', .5, .5)], 26.85, 1.0, .30, .1, 2600); put(timp(hz('D2'), .7), 26.97); put(glock(hz('D6'), .9, .14), 27.82, 1.0, .3)
# 14. ... out of these
wah('A3', 'G#3', 28.46, .34, .34); wah('F3', 'D3', 28.98, .62, .34); q = 2.65 / 5; [put(pizz(hz(x), vel=.30), 27.9 + q * j, 1.0, -.1) for j, x in enumerate(['D2', 'A1', 'D2', 'A#1', 'A1'])]; defen([('F3', 0, .45), ('E3', .5, .45), ('D3', 1, .9)], 29.62, .42, .30); [put(pizz(hz(x), vel=.13), 27.9 + q * (j + .5), 1.0, .25) for j in range(5) for x in ('F3', 'A3')]
# 15. from himself, to himself
q = 1.45 / 4; plain(up8(HD), 30.55, q, .22); defen(inv(HD, 'D4', -12), 30.55 + .5 * q, q, .32); [put(vibe(hz(x), 1.0, .14), 30.55 + q * j, 1.0, .4 * (-1) ** j) for j, x in enumerate(['D5', 'A4', 'F5', 'E5'])]; put(pizz(hz('D2'), vel=.32), 30.55); put(pizz(hz('G2'), vel=.30), 30.55 + 2 * q)
# 16. the years go by
_yr = lambda j: 32.05 + 1.34 * (j / 23) ** .92; [put(celesta(hz(name(midi('D4') + (0, 2, 3, 5, 7, 9, 10)[j % 7] + 12 * (j // 7))), .7, .16), _yr(j), 1.0, .3 * (-1) ** j) for j in range(23)]; put(pad(['D2', 'A2', 'F3', 'C4'], 1.5, .8, .2, .2), 31.98, .28); put(riser(1.2, .3, 200, 4000), 32.2, .10); osti_ = [put(strings([hz(x)], .19, .17 + .012 * j, .012, .05, 1700), 32.0 + .181 * j, 1.0, -.15) for j, x in enumerate(['D2', 'D2', 'F2', 'F2', 'G2', 'G2', 'A2', 'A2'])]
# 17. ... and he pays it back. Sure he does.
q = 2.55 / 5; st(['G2', 'D3', 'B3', 'G4'], 33.45, 1.05, .28, .10, .2, 2100); st(['D2', 'A2', 'F#3', 'D4'], 34.47, 1.45, .28, .08, .15, 2100); [put(ub(hz(x), q * .8, .36), 33.45 + q * j) for j, x in enumerate(['G2', 'D2', 'D2', 'A1', 'D2'])]; stl([('B4', 0, .45), ('D5', .5, .45), ('G5', 1, .9), ('F#5', 2, .45), ('E5', 2.5, .45), ('D5', 3, 1.6)], 33.45, q, .30, .2); [put(brush(.08), 33.45 + q * (j + .5)) for j in range(5)]; put(glock(hz('F#6'), .9, .13), 35.40, 1.0, .3); put(glock(hz('A6'), .9, .10), 35.50, 1.0, .3)
# 18. the judge wasn't convinced
put(tremolo(['D2', 'A2'], .92, .18, 8, 1000, .1, .1), 36.02); [put(pizz(hz(x), vel=.28), a) for x, a in (('D2', 36.02), ('F2', 36.52), ('G#2', 36.95))]; defen([('D3', 0, .16), ('C#3', .34, .16), ('D3', .68, .16), ('A2', 1.0, .3)][:2], 37.22, 1.0, .32); [put(pizz(hz('A1'), vel=.34), a) for a in (37.24, 37.58)]; put(rev_cymbal(.8, .26), 37.98)
# 19. dismissed
put(timp(hz('D2'), 1.0, 2.2), 38.78); put(boom(1.6, 1.0), 38.78, .26); st(['D2', 'A2', 'F3', 'D4'], 38.78, .62, .44, .012, .25, 2300); br([('D3', 0, .5), ('D2', 0, .5)], 38.78, 1.0, .40, -.2, 2100); [put(pizz(hz(x), vel=.28), 39.42 + .165 * j, 1.0, .1) for j, x in enumerate(['D4', 'C4', 'B3', 'A3', 'G3', 'F3'])]
# 20. his copy
q = .72; st(['D3', 'A3', 'F4'], 40.42, 1.4, .18, .15, .2, 1600); st(['G2', 'D3', 'B3'], 41.86, 1.36, .18, .15, .25, 1600); plain(T1[:3] + [('G4', 1.5, .45), ('F4', 2.05, .35), ('E4', 2.4, .35), ('D4', 2.75, 1.1)], 40.46, q, .24); defen([('D3', 0, .9), ('A2', 1, .8), ('G2', 2, .9), ('A2', 3, .8)], 40.46, q, .22); wah('F3', 'E3', 42.44, .7, .24)
# 21. filed under B
q = .115; [put(pizz(hz(x), vel=.15 + (.07 if j % 4 == 0 else 0)), 43.3 + q * j, 1.0, .3 - .03 * j) for j, x in enumerate((['D3', 'A3', 'D4', 'A3'] * 2 + ['F3', 'C4', 'F4', 'C4'] + ['G3', 'D4', 'G4', 'D4'] + ['A3', 'E4', 'G4', 'C#5']))]; put(ub(hz('D2'), .8, .34), 43.3); put(ub(hz('F2'), .4, .34), 44.22); put(ub(hz('G2'), .4, .34), 44.68); put(ub(hz('A2'), .4, .34), 45.14); hrp(['A3', 'C#4', 'E4', 'G4', 'A4', 'C#5', 'E5', 'G5'], 44.56, .055, .18); put(timp(hz('D2'), .5), 45.04)
# 22. all over the papers: the two of them, playing it together at last
q = 2.95 / 8; put(cymbal(.32, 1.8), 45.6, 1.0, .2); put(timp(hz('D2'), .7), 45.6); oom(45.6, 8, q, .40, br_=.10); [put(snr(.045 + .03 * (j % 2), 60 + j), 45.6 + q * (j + .5), 1.0, .1) for j in range(8)]; plain(up8(T1), 45.6, q, .28); plain(up8(T2), 45.6 + 4 * q, q, .28); defen(tr(T1, -1), 45.6, q, .28); defen(tr(T2, -1), 45.6 + 4 * q, q, .28); tune(fiddle, up8(T1), 45.6, .10, q, .05); tune(fiddle, up8(T2), 45.6 + 4 * q, .11, q, .05)
# 23. that's right
q = 2.75 / 5; oom(48.55, 5, q, .32, off=.14, br_=.06); hm([('A4', 0, .45), ('G4', .5, .45), ('F4', 1, .45), ('D4', 1.5, .9), ('F4', 3, .3), ('G4', 3.33, .3), ('G#4', 3.66, .3), ('A4', 4, .85)], 48.55, q, .20)
# 24. himself, against himself
q = .5; put(timp(hz('D2'), .6), 51.3); plain(up8(T1), 51.3, q, .26); defen(inv(T1, 'D4', -12), 51.3, q, .36); [put(pizz(hz(x), vel=.32), 51.3 + q * j, 1.0, -.1) for j, x in enumerate(['D2', 'G2', 'A2', 'C#3'])]; sroll(52.2, 53.26, .02, .10)
# 25. and the two of them, against Virginia
q = .37; put(timp(hz('D2'), .7), 53.3); [put(strings([hz(x)], q * .5, .22 + .012 * j, .012, .05, 1900), 53.3 + q * .5 * j, 1.0, -.15) for j, x in enumerate(['D2', 'D2', 'F2', 'F2', 'G2', 'G2', 'G#2', 'G#2', 'A2', 'A2', 'A2', 'A2'])]; plain(up8([('D4', 0, .45), ('F4', .5, .45), ('A4', 1, .45), ('G4', 1.5, .45), ('A4', 2, .45), ('C5', 2.5, .45), ('B4', 3, .45), ('C#5', 3.5, .45), ('E5', 4, 1.6)]), 53.3, q, .26); defen([('D3', 0, .45), ('F3', .5, .45), ('A3', 1, .45), ('G3', 1.5, .45), ('A3', 2, .45), ('C4', 2.5, .45), ('B3', 3, .45), ('A3', 3.5, .45), ('A3', 4, 1.6)], 53.3, q, .28); br([('A3', 0, .55), ('C#4', 0, .55)], 54.8, 1.0, .28, .1, 2500); sroll(54.4, 55.44, .03, .18); put(rev_cymbal(.9, .30), 54.6)
put(timp(hz('D2'), 1.0, 2.0), 55.52); st(['D2', 'A2', 'F#3', 'D4', 'A4'], 55.52, .16, .44, .008, .10, 2600); put(cymbal(.30, 1.4), 55.52, 1.0, .2)
plain(up8([('A4', 0, .13), ('D4', .16, .2)]), 55.92, 1.0, .24); defen(inv([('A4', 0, .13), ('D4', .16, .2)], 'D4', -12), 56.34, 1.0, .36); [(put(pizz(hz(x), vel=v), a)) for x, v, a in (('D2', .44, 56.72), ('A2', .28, 56.72), ('D3', .24, 56.72), ('F#3', .20, 56.72))]; put(glock(hz('D6'), .8, .12), 56.72, 1.0, .3)
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.0), (55.5, 1.0), (55.8, 1.25), (57.1, 1.1), (57.36, 0.0), (57.4, 0.0)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
OUT = [(4.55, 9.35, 1), (18.9, 20.3, 1), (31.95, 36.0, 1), (45.55, 51.3, 1)]; bed(air(70, 650), OUT, 0.0055, -0.35); bed(air(90, 1400), OUT, 0.0040, 0.35)   # open air
INS = [(-0.3, 4.6, 1), (9.35, 18.9, 1), (20.3, 32.0, 1), (36.0, 45.6, 1), (51.3, 57.3, 1)]; bed(air(60, 420), INS, 0.0050, 0.1); bed(room(DUR, 34)[:N], INS, 0.0040, -0.2)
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
fx.y *= 3.5; amb *= 4.2
mix = np.stack([voice, voice]) * 0.95 + music * music_g * (1 - 0.38 * duckv) + fx.y * (1 - 0.42 * duckv) + amb * (1 - 0.25 * duckv)
fo = int(1.0 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')


# ================= THE GHOST ARMY: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, in D minor: a wartime march for strings, brass and field drums, haunted by a theremin that plays the "ghost" tune.
# When the files are opened the same march comes back in D major, slow and warm. Then the air goes out of the tank.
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

def tankrun(d, vel=1.0, seed=6, rate=15):   # a tank: a radial engine you feel, tracks slapping round, the odd squeal
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); ph = np.cumsum(31 * (1 + .03 * np.sin(2 * np.pi * .7 * t))) / SR; e = sum(np.sin(2 * np.pi * h * ph + h) / h ** .7 for h in (1, 2, 3, 4, 6)) * (.8 + .2 * np.sin(2 * np.pi * ph / 2)); x = norm(e) + .6 * norm(filt(r.standard_normal(n), 60, 420)) * (.7 + .3 * np.sin(2 * np.pi * rate / 3 * t))
    for k in range(int(d * rate)):
        i = int((k + .3 * r.random()) / rate * SR); m = min(int(.06 * SR), n - i); tm = tt(max(m, 0))
        if m > 0: x[i:i + m] += r.uniform(.25, .6) * (np.sin(2 * np.pi * r.uniform(380, 900) * tm) + .6 * np.sin(2 * np.pi * r.uniform(1500, 2600) * tm)) * np.exp(-tm * 95)
    for k in range(int(d * 1.6)):
        i = int(r.uniform(0, max(.05, d - .3)) * SR); m = min(int(.22 * SR), n - i); tm = tt(m); f = r.uniform(1100, 1700); x[i:i + m] += .13 * np.sin(2 * np.pi * np.cumsum(f * (1 + .1 * np.sin(2 * np.pi * 9 * tm))) / SR) * np.sin(np.pi * tm / (m / SR)) ** 2
    return vel * norm(x)
def rubber(d=.3, f0=300, f1=520, vel=1.0, seed=4):   # a thumb dragged over a tight balloon
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); f = np.interp(t, [0, d * .6, d], [f0, f1, f1 * .82]) * (1 + .03 * filt(r.standard_normal(n), 10, 60) / .05 * .2); ph = np.cumsum(f) / SR; x = 2 * (ph % 1) - 1; x = x * (.55 + .45 * np.sign(np.sin(2 * np.pi * 47 * t)))
    return vel * norm(filt(x, 250, 3000)) * np.minimum(1, t / .02) * np.clip((d - t) / .06, 0, 1)
def bump(vel=1.0, f=92, seed=3):   # an air-filled drum: something soft and hollow being knocked
    r = np.random.default_rng(seed); n = int(.4 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-t * 26))) / SR) * np.exp(-t * 11) + .25 * filt(r.standard_normal(n), 200, 1500) * np.exp(-t * 50))
def compr(d, vel=1.0, f0=9, f1=13, seed=5):   # a small petrol air compressor
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); ph = np.cumsum(np.linspace(f0, f1, n)) / SR; p = np.exp(-(ph % 1) * 6); return vel * norm(filt(r.standard_normal(n), 70, 900) * p + .5 * np.sin(2 * np.pi * 8 * ph) * p + .12 * filt(r.standard_normal(n), 2500, 7000) * np.exp(-((ph + .5) % 1) * 14))
def airflow(d, vel=1.0, lo=900, hi=7000, seed=7): r = np.random.default_rng(seed); n = int(d * SR); return vel * norm(filt(r.standard_normal(n), lo, hi)) * seg(n, .03, .08)
def morse(txt, t0, dit, vol, f=690, pan=0.0):   # keyed tone from a field radio; returns the time it ends
    a = t0
    for ch in txt:
        if ch == ' ': a += 2 * dit; continue
        d = dit if ch == '.' else 3 * dit; n = int(d * SR); t = tt(n); x = (np.sin(2 * np.pi * f * t) + .12 * np.sin(6 * np.pi * f * t)) * seg(n, .004, .006); fx.add(x, a, vol, pan); fx.add(tkk(1.0, 2100, 3), a, vol * .5, pan); fx.add(tkk(1.0, 1600, 5), a + d, vol * .3, pan); a += d + dit
    return a
def static(d, vel=1.0, seed=9): r = np.random.default_rng(seed); n = int(d * SR); x = filt(r.standard_normal(n), 500, 3200); return vel * norm(x * (.6 + .4 * np.abs(filt(r.standard_normal(n), 2, 14)) / .02).clip(0, 3))
def plane(d, vel=1.0, seed=4, f=54):   # a slow spotter plane going over
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); b = np.interp(t, [0, d], [1.05, .93]); ph = np.cumsum(f * b) / SR; x = sum(np.sin(2 * np.pi * h * ph + .7 * h) / h ** .55 for h in range(1, 9)) * (.75 + .25 * np.sin(2 * np.pi * ph / 3)); return vel * norm(filt(x, 60, 1400) + .25 * filt(r.standard_normal(n), 200, 2400))
def spoke(d, vel=1.0, rate=16): n = int(d * SR); x = np.zeros(n); [x.__setitem__(slice(int(k / rate * SR), min(n, int(k / rate * SR) + 500)), .8 * np.exp(-tt(min(n, int(k / rate * SR) + 500) - int(k / rate * SR)) * 900) * np.sin(2 * np.pi * 3100 * tt(min(n, int(k / rate * SR) + 500) - int(k / rate * SR)))) for k in range(int(d * rate))]; return vel * norm(x)
def reelhum(d, vel=1.0, seed=6): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 120 * t) + .5 * np.sin(2 * np.pi * 240 * t) + .5 * filt(r.standard_normal(n), 1800, 5200) * (.7 + .3 * np.sin(2 * np.pi * 7 * t)))
march_ = lambda t0, t1, dt, vol, seed=1, pan=0.0, n=3: [fx.add(low(boot(1.0, seed + 7 * j + k), 1800), t0 + dt * j + .035 * hsh(j * 5 + k, seed), vol * (.6 + .5 * hsh(j, seed + k)), pan + .5 * (hsh(k, 9) - .5)) for j in range(int((t1 - t0) / dt)) for k in range(n)]
pin_t = lambda j: 34.94 + .15 * j if j < 3 else 35.50 + .86 * ((j - 3) / 17) ** .9
horn_far = lambda d, seed: fade(low(tankrun(d, 1.0, seed), 520), .1, .15)
# 1. four men, one tank
march_(0.05, 2.0, .36, .030, 3); fx.add(rubber(.34, 250, 420, 1.0, 4), .12, .034, -.2); fx.add(bump(1.0, 84), .30, .090, 0); fx.add(rubber(.26, 330, 260, 1.0, 6), 1.02, .024, .3); fx.add(rubber(.22, 300, 460, 1.0, 8), 1.62, .020, -.2); fx.add(low(creak(.3, 1.0, 180, 21), 1500), .7, .012, .3); [fx.add(lark(1.0, .8, 3 + j), a, .006, p) for j, (a, p) in enumerate(((.4, .6), (1.5, -.6)))]
fx.add(shaped(whoosh(.5, 1.0), [(0, .2), (.18, 1), (.5, 0)]), 0.0, .034, 0)
# 2. two men with bicycles
march_(2.08, 3.3, .23, .036, 30, 0, 2); fx.add(spoke(.7, 1.0, 13), 2.10, .012, .5); fx.add(rubber(.24, 280, 400, 1.0, 9), 2.42, .024, .1); fx.add(gasp(5), 2.70, .036, -.3); fx.add(gasp(8), 2.86, .030, .3); fx.add(tbell(1.0), 3.02, .012, .4)
# 3. through the field glasses
fx.add(horn_far(1.2, 11), 3.34, .050, 0); fx.add(low(clack(1.0, 5), 2400), 3.36, .018, 0); fx.add(low(tap(1.0), 1500), 3.86, .012, .2)
# 4. he believes it
fx.add(silk(.25, 1.0, 61), 4.66, .016, 0); fx.add(low(clack(1.0, 8), 2000), 4.92, .022, 0); fx.add(gasp(11), 5.0, .020, -.1); fx.add(horn_far(1.1, 12), 4.46, .020, .2)
# 5. a finger in the armour
walkn(5.56, 6.2, 60, .026, .30); fx.add(rubber(.30, 240, 620, 1.0, 11), 6.34, .064, -.2); fx.add(bump(1.0, 72), 6.44, .080, -.2); [fx.add(rubber(.16, 420 - 40 * j, 340 - 40 * j, 1.0, 20 + j), 6.72 + .19 * j, .026 * .7 ** j, -.2) for j in range(3)]; fx.add(rubber(.2, 500, 300, 1.0, 15), 7.10, .018, -.2)
# 6. everybody off
fx.add(fade(motor(1.9, 15, 15, 1.0, 9), .05, .2), 7.66, .030, .3); walkn(7.7, 9.5, 70, .024, .42); [(fx.add(low(thud(1.0, 21 + k, 110), 900), a, .070, p), fx.add(low(creak(.2, 1.0, 210, 22 + k), 1500), a - .42, .014, p)) for k, (a, p) in enumerate(((8.12, .4), (8.92, .2)))]; fx.add(rattle(.3, 1.0, 4), 8.13, .012, .4); fx.add(flap(1.8, 1.0, 9), 7.7, .012, -.6); fx.add(walla(1.9, 31), 7.66, .010, .2)
# 7. eleven hundred of them
march_(9.6, 12.6, .30, .018, 90, 0, 4); fx.add(fade(walla(3.1, 33), .1, .2), 9.58, .018, -.1); fx.add(fade(motor(2.9, 17, 21, 1.0, 11), .2, .4), 9.7, .026, .3); fx.add(horn2(.16, 392, 1.0), 10.7, .010, .4); fx.add(flap(2.6, 1.0, 9), 9.6, .010, -.5)
# 8. artists, actors, sound men
[fx.add(scribble(.16, 1.0, 40 + j), 12.74 + .20 * j, .016, -.2) for j in range(4)]; fx.add(clink(1.0, 5), 13.36, .010, -.3); [fx.add(shaped(whoosh(.36, 1.0), [(0, .1), (.18, 1), (.36, .1)]), a, .026, p) for a, p in ((13.54, .2), (14.52, .2))]; fx.add(silk(.2, 1.0, 64), 14.06, .018, 0); fx.add(shaped(claps(.5, 1.0, 5, 60), [(0, .3), (.2, 1), (.5, 0)]), 14.10, .010, 0)
fx.add(reelhum(.85, 1.0), 14.74, .012, 0); fx.add(low(tankrun(.8, 1.0, 31), 1600), 14.86, .030, .1); fx.add(tkk(1.0, 1800, 9), 14.82, .024, 0)
# 9. the real thing
fx.add(shaped(tankrun(2.75, 1.0, 40), [(0, .55), (.5, .8), (1.4, 1), (2.2, .9), (2.75, .6)]), 15.58, .150, .2); fx.add(low(rattle(2.4, 1.0, 9), 2600), 15.7, .016, .4); fx.add(fade(low(wheels(2.7, 1.0, 14), 300), .05, .2), 15.6, .050, 0)
# 10. just add air
fx.add(fade(compr(1.8, 1.0), .03, .1), 18.3, .044, -.5); fx.add(shaped(airflow(1.5, 1.0), [(0, .4), (.3, 1), (1.1, .8), (1.5, 0)]), 18.3, .030, .2); [fx.add(rubber(.34, 180 + 50 * j, 300 + 80 * j, 1.0, 30 + j), 18.42 + .30 * j, .026, .2) for j in range(4)]; fx.add(bump(1.0, 110), 19.26, .070, .2); fx.add(popx(1.0, 300), 19.58, .034, .3); fx.add(rubber(.2, 520, 420, 1.0, 40), 19.66, .022, .3)
# 11. two men and a jeep
[fx.add(low(boot(1.0, 110 + j), 1900), 20.14 + .15 * j, .036, .3 * (-1) ** j) for j in range(7)]; [fx.add(bump(1.0, 130 + 10 * j), 20.24 + .27 * j, .026, 0) for j in range(4)]; fx.add(rubber(.2, 300, 420, 1.0, 44), 20.5, .018, 0)
# 12. on the wire
fx.add(reelhum(1.22, 1.0, 8), 21.22, .022, 0); fx.add(clack(1.0, 6), 21.46, .046, 0); fx.add(shaped(low(tankrun(.95, 1.0, 50), 2000), [(0, 0), (.25, .7), (.95, 1)]), 21.5, .060, 0); fx.add(static(.9, 1.0), 21.5, .006, 0); fx.add(fade(crickets(1.2, 1.0, 2), .05, .1), 21.2, .006, .5)
# 13. an army made of sound
fx.add(shaped(tankrun(2.0, 1.0, 60, 19), [(0, .8), (.8, 1), (1.6, 1), (2.0, .4)]), 22.43, .150, -.3); fx.add(shaped(tankrun(2.0, 1.0, 61, 12), [(0, .3), (1.0, 1), (2.0, .4)]), 22.45, .070, .5); march_(22.5, 24.3, .28, .020, 130, .3, 4); fx.add(fade(low(walla(1.9, 41), 1600), .2, .3), 22.5, .012, .4); fx.add(horn2(.2, 330, 1.0), 23.5, .010, .6); fx.add(boom(1.6, 1.0), 22.44, .070, 0)
# 14. dots and dashes
morse('-.. . -.-. --- -.--', 24.50, .052, .026, 690, -.3); morse('. -..- . .-. -.-. .. ... .', 24.62, .046, .013, 840, .4); fx.add(fade(static(2.0, 1.0, 4), .05, .1), 24.44, .010, .2); fx.add(paper(1.0, .16), 25.76, .014, .4)
# 15. somebody else's number
[fx.add(low(scrape(.07, 1.0, 50 + j), 2600), 26.54 + .09 * j, .014, 0) for j in range(3)]; fx.add(rip(1.0, 4), 26.90, .018, .1); fx.add(low(clink(1.0, 7), 3000), 27.30, .010, .4)
# 16. little flags
fx.add(oldphone(.34, 1.0), 27.90, .008, -.6); [fx.add(low(tap(1.0), 1500), a, v, .1) for a, v in ((28.02, .050), (28.42, .054), (28.86, .060))]; fx.add(gasp(21), 28.94, .014, .2)
# 17. across the river
fx.add(fade(wind(2.5, 1.0, 14, 380), .1, .2), 29.3, .026, 0); fx.add(horn_far(2.5, 70), 29.3, .046, .1); [fx.add(low(silk(.2, 1.0, 66 + j), 2200), 29.66 + .22 * j, .012, .3 * (-1) ** j) for j in range(3)]; fx.add(gasp(23), 30.02, .022, 0); fx.add(fade(low(crowd(1.15, 1.0, 12, .9), 700), .2, .2), 30.64, .010, 0)
# 18. laundry for men who don't exist
fx.add(flap(1.0, 1.0, 9), 31.84, .024, -.1); fx.add(fade(crackle(2.9, 1.0), .05, .3), 31.8, .022, .3); fx.add(silk(.22, 1.0, 71), 31.96, .014, -.2); fx.add(fade(low(walla(2.2, 45), 1500), .5, .3), 32.5, .010, .1); [fx.add(low(clink(1.0, 20 + j), 3600), 32.9 + .5 * j, .008, .4) for j in range(3)]; fx.add(shaped(whoosh(1.5, 1.0), [(0, 0), (.7, 1), (1.5, 0)]), 32.7, .018, 0)
# 19. pins in the map
[(fx.add(low(tap(1.0), 1900), pin_t(j), .030 + .010 * hsh(j, 4), -.35 + .035 * j), fx.add(tkk(1.0, 1500 + 60 * j, 80 + j), pin_t(j), .010, -.35 + .035 * j)) for j in range(21)]; fx.add(paper(1.0, .3), 34.74, .016, 0)
# 20. from above, it's all real
fx.add(shaped(plane(2.05, 1.0), [(0, .5), (.8, 1), (2.05, .55)]), 36.68, .070, -.1); fx.add(fade(wind(2.0, 1.0, 16, 600), .08, .15), 36.7, .030, .2); fx.add(shaped(whoosh(.5, 1.0), [(0, .2), (.2, 1), (.5, 0)]), 36.68, .034, 0)
# 21. the crazy part
fx.add(fade(wind(1.4, 1.0, 17, 300), .1, .1), 38.68, .008, 0); fx.add(silk(.2, 1.0, 74), 39.04, .010, .1)
# 22. secret
fx.add(silk(.2, 1.0, 75), 40.4, .012, 0); fx.add(stampx(1.0), 40.82, .150, 0); fx.add(boom(1.4, 1.0), 40.82, .070, 0); fx.add(low(rattle(.2, 1.0, 5), 1800), 40.84, .012, .2)
# 23. decades in a box
fx.add(slam(1.0), 41.34, .040, 0); [fx.add(tkk(1.0, 1400 if j % 2 else 1100, 90 + j), 41.42 + .11 * j, .020, .25 * (-1) ** j) for j in range(10)]; fx.add(fade(low(reelhum(1.15, 1.0, 12), 700), .05, .1), 41.36, .010, 0); fx.add(tkk(1.0, 5200, 6), 41.7, .006, -.3)
# 24. open it
fx.add(silk(.2, 1.0, 77), 42.8, .010, 0); fx.add(stampx(1.0), 43.20, .110, 0); fx.add(paper(1.0, .42), 43.60, .050, -.1); fx.add(paper(1.0, .25), 43.92, .020, .1)
# 25. Grandpa did what?
fx.add(fade(low(room(1.75, 44), 600), .1, .2), 44.2, .006); [fx.add(tkk(1.0, 1300 if j % 2 else 1050, 100 + j), 44.4 + .5 * j, .009, -.5) for j in range(3)]; fx.add(giggle(1.0, 54, 520), 45.18, .014, -.3); fx.add(paper(1.0, .14), 45.1, .010, 0)
# 26. out of the mist
march_(46.0, 47.55, .44, .030, 160, 0, 5); fx.add(lark(1.0, 1.2, 8), 46.2, .007, -.5)
# 27. masters of deception ... and out comes the plug
fx.add(bump(1.0, 80), 47.98, .040, .2); [fx.add(lark(1.0, 1.0, 11 + j), 47.7 + .9 * j, .006, .5 * (-1) ** j) for j in range(4)]; fx.add(popx(1.0, 260), 48.98, .060, .2)
fx.add(shaped(airflow(2.5, 1.0, 700, 6000, 9), [(0, .9), (.5, 1), (1.6, .55), (2.5, 0)]), 49.0, .050, .2); _n = int(1.9 * SR); _t = tt(_n); _f = np.interp(_t, [0, .5, 1.3, 1.9], [520, 430, 250, 140]) * (1 + .05 * np.sin(2 * np.pi * 19 * _t)); fx.add(norm(filt(2 * ((np.cumsum(_f) / SR) % 1) - 1, 200, 2200)) * np.interp(_t, [0, .05, 1.2, 1.9], [0, 1, .6, 0]), 49.02, .030, .2)
[fx.add(rubber(.3, 260 - 30 * j, 200 - 25 * j, 1.0, 50 + j), 49.5 + .42 * j, .018, .2) for j in range(4)]; fx.add(low(bump(1.0, 60), 500), 51.0, .050, .2); fx.add(giggle(1.0, 61, 300), 50.2, .008, .5)
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.0), (50.6, 1.0), (51.45, 0.35), (51.6, 0.0)]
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

def ther(seq, t0, bt, v=.2, pan=.15, gl=.07, vib=.011):   # a theremin: one voice that never lets go of the note, only slides to the next
    T = max(b + d for _, b, d in seq) * bt; n = int((T + .25) * SR); t = tt(n); f = np.full(n, np.log2(hz(seq[0][0]))); a = np.zeros(n)
    for q, b, d in seq: i = int(b * bt * SR); f[i:] = np.log2(hz(q)); a[i:min(n, int((b + d) * bt * SR))] = 1.0
    k = max(2, int(gl * SR)); w = np.hanning(k); w /= w.sum(); f = np.convolve(np.pad(f, (k, k), mode='edge'), w, 'same')[k:-k]; a = np.convolve(np.pad(a, (k, k)), w, 'same')[k:-k]
    dv = np.convolve(np.pad((np.abs(np.gradient(f)) < 1e-7).astype(float), (4000, 4000), mode='edge'), np.ones(4000) / 4000, 'same')[4000:-4000]; ph = np.cumsum(2 ** f * (1 + vib * dv * np.sin(2 * np.pi * 5.7 * t))) / SR; x = np.sin(2 * np.pi * ph) + .30 * np.sin(4 * np.pi * ph) + .16 * np.sin(6 * np.pi * ph) + .05 * np.sin(8 * np.pi * ph)
    put(v * x / 1.3 * a * (1 + .12 * np.sin(2 * np.pi * 5.7 * t + 1) * dv), t0, 1.0, pan)
def snr(vel=1.0, seed=1, d=.16): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(.8 * filt(r.standard_normal(n), 900, 8500) * np.exp(-t * 26) + .7 * np.sin(2 * np.pi * np.cumsum(205 * (1 + .4 * np.exp(-t * 60))) / SR) * np.exp(-t * 30)) * np.minimum(1, t / .0008)
def cad(t0, n, bt, v=.16, pan=.1, seed=1):   # a field-drum cadence, four beats to the bar
    P = ((0, 1), (.5, .35), (.75, .45), (1, .8), (1.5, .3), (1.75, .4), (2, .95), (2.25, .3), (2.5, .5), (2.75, .3), (3, .9), (3.25, .35), (3.5, .6), (3.625, .3), (3.75, .7))
    for k in range(int(np.ceil(n / 4))): [put(snr(v * g, seed + int(b * 8) + k), t0 + (4 * k + b) * bt, 1.0, pan) for b, g in P if 4 * k + b < n - .01]
def sroll(t0, t1, v0, v1, pan=.1): N_ = int((t1 - t0) * 24); [put(snr(v0 + (v1 - v0) * (j / N_) ** 1.5, 40 + j, .10), t0 + j / 24, 1.0, pan) for j in range(N_)]
def osti(t0, t1, roots, step, v=.16, b=1700):   # low strings, digging in: root root fifth root / octave root fifth flat-seventh
    k = 0; W = (0, 0, 7, 0, 12, 0, 7, 10); span = (t1 - t0) / len(roots)
    while t0 + k * step < t1 - .02:
        a = t0 + k * step; r = hz(roots[min(len(roots) - 1, int((a - t0 + 1e-6) / span))]); put(strings([r * 2 ** (W[k % 8] / 12)], step * 1.05, v * (1.25 if k % 4 == 0 else .85), .012, .05, b), a, 1.0, -.15); k += 1
plus = lambda seq, k: [(a, b + k, d) for a, b, d in seq]
cele = lambda seq, t0, bt, v=.2, pan=.1: [put(celesta(hz(a), max(.8, d * bt * 1.8), v), t0 + b * bt, 1.0, pan) for a, b, d in seq]
# ---- the march, and the ghost that walks behind it
M1 = [('D4', 0, .7), ('F4', .75, .25), ('A4', 1, .95), ('G#4', 2, .5), ('A4', 2.5, .5), ('D5', 3, .95)]
M2 = [('C5', 0, .7), ('A#4', .75, .25), ('A4', 1, .95), ('F4', 2, .5), ('E4', 2.5, .5), ('D4', 3, .95)]
GH = [('A4', 0, 1.0), ('D5', 1, .5), ('C#5', 1.5, .5), ('A#4', 2, .5), ('A4', 2.5, 1.5)]
WM = [('D4', 0, .7), ('F#4', .75, .25), ('A4', 1, .95), ('G4', 2, .5), ('A4', 2.5, .5), ('D5', 3, 1.4)]   # the same march, forgiven: D major
# 1. an army you can carry
q = .513; put(boom(1.8, 1.0), 0, .34); put(timp(hz('D2'), .9), 0); put(cymbal(.30, 1.8), 0, 1.0, .2); cad(0, 4, q, .20); osti(0, 2.05, ['D2', 'D2', 'A#1', 'A1'], q / 4, .17); br(M1, 0, q, .34, -.1, 3000); br([('D3', 0, 1.9), ('A#2', 2, .95), ('A2', 3, .95)], 0, q, .26, -.3, 1500); ther([('A5', .5, 1.4), ('G#5', 2, .5), ('A5', 2.5, 1.4)], 0, q, .11, .3)
# 2. what the French saw
q = 1.29 / 2.5; [put(pizz(hz(x), vel=.34), 2.05 + q * .5 * j, 1.0, -.1) for j, x in enumerate(['D2', 'A2', 'D3', 'A2', 'G#2'])]; tune(clar, [('D5', 0, .22), ('C#5', .25, .22), ('D5', .5, .4), ('F5', 1, .25), ('E5', 1.25, .25), ('G#4', 1.5, .9)], 2.07, .20, q, .15); [put(woodblock(.10, 700), 2.05 + q * (.25 + .5 * j), 1.0, .3) for j in range(4)]
# 3-4. what the enemy saw
put(tremolo(['D2', 'A2', 'D3', 'G#3'], 1.08, .34, 11, 1900, .1, .05), 3.34); osti(3.34, 4.44, ['D2', 'D#2'], .1375, .16); br([('D3', 0, .5), ('D#3', .55, .5)], 3.34, 1.0, .32, -.2, 1700); sroll(3.6, 4.42, .03, .16); put(timp(hz('D2'), .7), 3.34); put(timp(hz('D2'), .8), 4.46); st(['D2', 'A2', 'D3', 'F3', 'G#3'], 4.46, .42, .36, .02, .2, 2300); wah('A3', 'D3', 4.95, .52, .24); [put(pizz(hz(x), vel=.28), 4.98 + .14 * j, 1.0, .1) for j, x in enumerate(['A3', 'F3', 'D3', 'C#3'])]
# 5. it was called the Ghost Army
put(pad(['D2', 'A2', 'F3', 'C4'], 1.1, .8, .15, .3), 5.55, .30); put(pad(['A#1', 'F2', 'D3', 'A3'], 1.0, .8, .2, .2), 6.62, .30); ther([('A4', 0, .8), ('D5', .8, .7), ('F5', 1.5, .5), ('E5', 2.0, .4), ('A#4', 2.4, .4), ('A4', 2.8, 1.2)], 5.58, .52, .27, .1); [put(harp(hz(x), 1.4, .17), 5.60 + .13 * k, 1.0, -.4 + .05 * k) for k, x in enumerate(['D3', 'A3', 'D4', 'F4', 'A4', 'C5', 'D5', 'F5', 'A#3', 'D4', 'F4', 'A4', 'D5', 'F5'])]; put(timp(hz('D2'), .4), 5.55); [put(pizz(hz(x), vel=.30), 6.42 + .16 * j, 1.0, -.2) for j, x in enumerate(['D3', 'C#3'])]
# 6-7. Camp Forrest, 1944
q = .4183; cad(7.66, 12, q, .17); [put(bdrum(.42), 7.66 + 2 * q * j) for j in range(6)]; [put(ub(hz(x), q * .8, .40), 7.66 + q * j) for j, x in enumerate(['D2', 'A1', 'D2', 'A1', 'G2', 'D2', 'A2', 'A1', 'D2', 'F2', 'G2', 'A2'])]
[put(pizz(hz(x), vel=.17), 7.66 + q * (j + .5), 1.0, .25) for j in range(8) for x in ((['F3', 'A3'], ['F3', 'A3'], ['F3', 'A3'], ['F3', 'A3'], ['G3', 'A#3'], ['G3', 'A#3'], ['E3', 'C#4'], ['E3', 'G3'])[j])]
tune(clar, M1, 7.66, .22, q, .2); tune(clar, M2, 7.66 + 4 * q, .22, q, .2)
br([('F4', 0, .7), ('G4', .75, .25), ('A4', 1, .95), ('C5', 2, .5), ('D5', 2.5, .5), ('E5', 3, .9)], 7.66 + 8 * q, q, .34, -.1, 3200); st(['D2', 'A2', 'F3', 'D4'], 7.66 + 8 * q, 2 * q, .26, .1, .1, 2200); st(['A2', 'E3', 'C#4', 'G4'], 7.66 + 10 * q, 2 * q, .32, .08, .08, 2500); put(rev_cymbal(1.0, .30), 11.66); sroll(12.0, 12.66, .04, .18)
# 8. an artist, an actor, a man who collects sounds
put(cymbal(.22, 1.2), 12.68, 1.0, .2); put(harp(hz('D3'), 1.2, .24), 12.70); st(['D3', 'F#3', 'A3'], 12.70, .82, .15, .08, .1, 1700); tune(clar, [('A4', 0, .3), ('B4', .33, .3), ('C#5', .66, .3), ('D5', 1, .5), ('F#5', 1.6, .8)], 12.72, .22, .34, .15); [put(pizz(hz(x), vel=.22), 12.70 + .23 * j, 1.0, -.2) for j, x in enumerate(['D3', 'A2', 'F#3', 'A2'])]
[put(mt(hz(x), d, .20), 13.70 + a, 1.0, .1) for x, a, d in (('A4', 0, .12), ('A4', .16, .10), ('A4', .28, .10), ('D5', .42, .36))]; st(['D3', 'A3', 'D4', 'F#4'], 14.12, .36, .26, .03, .1, 2400); sroll(13.66, 14.08, .03, .12)
[put(vibe(hz(x), 1.2, .16), 14.72 + .15 * j, 1.0, .1) for j, x in enumerate(['G4', 'A#4', 'C#5', 'E5', 'G5'])]; put(tremolo(['A2', 'E3', 'G3', 'C#4'], .82, .20, 8, 1700, .1, .05), 14.74); put(riser(.7, .3, 200, 4000), 14.86, .10)
# 9. over thirty tons apiece
q = 2.7 / 6; osti(15.6, 18.28, ['D2', 'D2', 'A#1', 'A1'], q / 4, .22, 1500); [put(timp(hz(x), .8), 15.6 + q * j) for j, x in enumerate(['D2', 'D2', 'A2', 'D2', 'A#1', 'A1'])]; br([('D3', 0, .95), ('F3', 1, .95), ('G#3', 2, .5), ('A3', 2.5, .5), ('A#3', 3, .95), ('A3', 4, 1.8)], 15.6, q, .40, -.2, 2100); br([('D2', 0, 1.9), ('D2', 2, .95), ('A#1', 3, .95), ('A1', 4, 1.8)], 15.6, q, .34, -.3, 1100); [put(snr(.12 * g, 70 + j), 15.6 + q * j / 2, 1.0, .15) for j, g in enumerate((1, .5, 1, .5, 1, .5, 1, .5, 1, .6, 1, 1))]; put(cymbal(.32, 1.8), 15.6, 1.0, .2)
# 10. ... or 93 pounds
_n = int(1.0 * SR); _t = tt(_n); _f = 73.4 * 2 ** np.interp(_t, [0, .15, .85, 1.0], [0, .1, 1.9, 2.0]); _p = 2 * np.pi * np.cumsum(_f) / SR; put((np.sin(_p) + .6 * np.sin(2 * _p) + .3 * np.sin(3 * _p)) * seg(_n, .05, .06) * .22, 18.32, 1.0, -.1); ther([('D4', 0, .1), ('D5', .12, .55), ('A5', .7, .5), ('G#5', 1.25, .12), ('A5', 1.4, .4)], 18.34, 1.0, .20, .2, .22)
[put(pizz(hz(x), vel=.30), 18.32 + .165 * j, 1.0, -.2) for j, x in enumerate(['D2', 'E2', 'F2', 'G2', 'A2', 'B2', 'C#3'])]; put(glock(hz('D6'), .9, .12), 19.58, 1.0, .3); st(['D3', 'A3', 'F#4'], 19.56, .40, .22, .02, .1, 2300); put(timp(hz('D2'), .5), 19.26)
# 11. hup, hup, hup
[put(bassoon(hz(x), .12, .34), 20.12 + .27 * j) for j, x in enumerate(['D2', 'A2', 'D2', 'A2'])]; [put(pizz(hz(x), vel=.2), 20.12 + .27 * j + .135, 1.0, .25) for j, x in enumerate(['A3', 'F3', 'A3', 'C#4'])]; tune(clar, [('F5', 0, .4), ('E5', .5, .4), ('D5', 1, .4), ('C#5', 1.5, .4), ('E5', 2, .4), ('A4', 2.5, .4), ('D5', 3, .9)], 20.12, .19, .27, .15); [put(woodblock(.12, 760), 20.12 + .135 * j, 1.0, .3 * (-1) ** j) for j in range(8)]
# 12. on a spool of wire
put(pad(['D2', 'A2', 'F3'], 1.2, .8, .1, .2), 21.2, .28); put(riser(1.0, .4, 120, 3000), 21.46, .16); ther([('A4', 0, .55), ('A#4', .55, .65)], 21.26, 1.0, .16, .2); put(rev_cymbal(.9, .36), 21.54)
# 13. thousands who were never there
q = 1.98 / 4; put(boom(2.0, 1.0), 22.44, .40); put(cymbal(.40, 2.0), 22.44, 1.0, .2); osti(22.44, 24.40, ['D2', 'F2', 'A#1', 'A1'], q / 4, .22, 1700); br([('D3', 0, .95), ('F3', 1, .95), ('A#3', 2, .95), ('A3', 3, .95)], 22.44, q, .36, -.2, 2300); st(['D3', 'A3', 'D4', 'F4', 'A4'], 22.44, .96, .34, .05, .1, 2700); st(['A#2', 'F3', 'D4', 'A4'], 23.43, .48, .32, .05, .08, 2700); st(['A2', 'E3', 'C#4', 'A4'], 23.92, .48, .34, .05, .1, 2700); ther([('D5', 0, 1.0), ('F5', 1, .5), ('E5', 1.5, .5), ('D5', 2, .5), ('C#5', 2.5, .5), ('A4', 3, 1.0)], 22.46, q, .27, .15); [put(timp(hz('D2'), .7), 22.44 + q * j) for j in range(4)]; cad(22.44, 4, q, .14)
# 14. messages from nobody
q = .13; [put(syn(hz('D3'), .09, .15 * g, 1300), 24.44 + q * j, 1.0, -.2) for j, g in enumerate((1, 0, .5, .5, 1, .5, 0, .6, 1, 0, .5, .5, 1, .5, .6, 0)) if g]; [put(pizz(hz(x), vel=.26), 24.44 + .52 * j, 1.0, -.1) for j, x in enumerate(['D2', 'C2', 'A#1', 'A1'])]; tune(bassoon, [('A3', 0, .4), ('F3', .5, .4), ('G3', 1, .4), ('E3', 1.5, .4), ('F3', 2, .9), ('C#3', 3, .8)], 24.46, .22, .52, -.15); put(pad(['D3', 'F3', 'A3'], 1.9, .8, .2, .2), 24.44, .14)
# 15. borrowed numbers
[put(pizz(hz(x), vel=.28), 26.5 + .223 * j, 1.0, -.1) for j, x in enumerate(['D2', 'A2', 'D#2', 'A2', 'E2', 'A2'])]; tune(clar, [('D5', 0, .4), ('F5', .5, .4), ('E5', 1, .2), ('D#5', 1.25, .2), ('D5', 1.5, .4), ('A4', 2, .8)], 26.52, .19, .446, .15)
# 16. three little flags, three little shocks
put(tremolo(['D3', 'F3', 'G#3'], 1.40, .18, 10, 1700, .1, .05), 27.86); [(stab(ch, a, v), put(timp(hz('D2'), .5 + .12 * k), a)) for k, (ch, a, v) in enumerate(((['D3', 'G#3', 'D4'], 28.02, .26), (['D#3', 'A3', 'D#4'], 28.42, .30), (['E3', 'A#3', 'E4', 'G4'], 28.86, .36)))]
# 17. listening in the dark
put(tremolo(['D2', 'A2', 'D3', 'F3'], 1.25, .26, 9, 1300, .15, .1), 29.32); put(tremolo(['D#2', 'A#2', 'G3', 'C#4'], 1.18, .30, 11, 1700, .1, .05), 30.60); [put(field(.30 + .03 * j), 29.36 + .305 * j) for j in range(8)]; ther([('A4', 0, .9), ('G#4', .9, .4), ('A4', 1.35, .5), ('A#4', 1.9, .55)], 29.40, 1.0, .20, .2, .12); put(riser(1.1, .4, 150, 4500), 30.66, .16); br([('D3', 0, 1.1)], 30.62, 1.0, .24, -.2, 1400)
# 18. from eleven hundred to thirty thousand
q = 2.92 / 8; [put(ub(hz(x), q * .8, .34), 31.8 + q * j) for j, x in enumerate(['D2', 'A1', 'F2', 'A1', 'G1', 'D2', 'A1', 'A1'])]; [put(snr((.05 + .017 * j) * g, 90 + 4 * j + k), 31.8 + q * (j + b), 1.0, .1) for j in range(8) for k, (b, g) in enumerate(((0, 1), (.5, .6), (.75, .6)))]; tune(horn, [('D4', 0, 1.4), ('F4', 1.5, .5), ('A4', 2, 1.9)], 31.8, .26, q, -.15); st(['D3', 'A3', 'F4'], 31.8, 2 * q, .16, .15, .1, 1700); st(['F3', 'C4', 'A4'], 31.8 + 2 * q, 2 * q, .22, .12, .1, 2000); st(['G2', 'D3', 'A#3', 'D5'], 31.8 + 4 * q, 2 * q, .28, .10, .1, 2400); st(['A2', 'E3', 'C#4', 'E5'], 31.8 + 6 * q, 2 * q, .34, .08, .08, 2800); br([('A#4', 4, .95), ('D5', 5, .95), ('E5', 6, 1.8)], 31.8, q, .32, .1, 3200); put(rev_cymbal(1.2, .34), 33.5)
# 19. twenty times
q = .245; osti(34.72, 36.68, ['D2', 'C2', 'A#1', 'A1'], q / 2, .19, 1900); put(cymbal(.24, 1.2), 34.72, 1.0, .2); [put(pizz(hz(x), vel=.24), pin_t(j), 1.0, -.35 + .035 * j) for j, x in enumerate(['D3', 'E3', 'F3', 'G3', 'A3', 'A#3', 'C#4', 'D4', 'E4', 'F4', 'G4', 'A4', 'A#4', 'C#5', 'D5', 'E5', 'F5', 'G5', 'A5', 'A#5', 'C#6'])]; sroll(35.6, 36.66, .03, .18); br([('D3', 0, 1.9), ('C3', 2, 1.9), ('A#2', 4, 1.9), ('A2', 6, 1.9)], 34.72, q, .28, -.2, 1700)
# 20. an army seen from the air
q = 1.94 / 4; put(boom(2.0, 1.0), 36.7, .36); put(timp(hz('A#1'), .8), 36.7); put(cymbal(.42, 2.2), 36.7, 1.0, .2); st(['A#1', 'F2', 'D3', 'A#3', 'F4', 'D5'], 36.7, .95, .42, .05, .1, 2800); st(['C2', 'G2', 'E3', 'C4', 'G4'], 37.67, .47, .38, .05, .08, 2800); st(['D2', 'A2', 'F3', 'D4', 'A4'], 38.16, .44, .40, .05, .15, 2800); br([('F4', 0, .7), ('A#4', .75, .25), ('D5', 1, .95), ('E5', 2, .5), ('C5', 2.5, .5), ('D5', 3, 1.0)], 36.7, q, .36, .1, 3300); osti(36.7, 38.6, ['A#1', 'A#1', 'C2', 'D2'], q / 4, .16, 1800); cad(36.7, 4, q, .13)
# 21. the crazy part
put(pizz(hz('D2'), vel=.40), 38.70); ther([('A4', 0, .5), ('A#4', .5, .3), ('A4', .8, .42)], 38.76, 1.0, .18, .15, .10); put(pizz(hz('A2'), vel=.26), 39.16, 1.0, -.1); put(pizz(hz('G#2'), vel=.30), 39.46, 1.0, -.1); put(rev_cymbal(.8, .26), 39.98)
# 22-23. sealed, and shelved
put(tremolo(['D2', 'A2', 'C#3'], .72, .22, 9, 1200, .1, .05), 40.07); put(timp(hz('D2'), 1.0, 2.0), 40.82); st(['D2', 'G#2', 'D3', 'F3'], 40.82, .48, .42, .015, .25, 2100); br([('D2', 0, .5)], 40.82, 1.0, .40, -.2, 1500)
put(pad(['D2', 'A2', 'E3', 'F3'], 1.2, .8, .1, .2), 41.34, .30); cele([(x, j, 1) for j, x in enumerate(['A5', 'F5', 'E5', 'D5', 'C5', 'A4', 'G4', 'F4', 'E4', 'C#4'])], 41.42, .108, .20, 0); ther([('D5', 0, .5), ('A4', .5, .6)], 41.42, 1.0, .10, .3, .3)
# 24. declassified
st(['A2', 'E3', 'B3'], 42.52, .68, .20, .15, .1, 1700); put(timp(hz('A1'), .7), 43.20); st(['A2', 'E3', 'G3', 'C#4'], 43.20, .52, .30, .02, .1, 2200); hrp(['A3', 'C#4', 'E4', 'G4', 'A4', 'C#5', 'E5', 'G5', 'A5', 'C#6'], 43.60, .058, .20); put(rev_cymbal(.8, .24), 43.50); tune(horn, [('E4', 0, .45), ('A4', .5, .9)], 43.24, .24, .65, -.1)
# 25. now he can tell them
q = 1.76 / 4; st(['D2', 'A2', 'F#3', 'D4', 'A4'], 44.2, .90, .26, .12, .15, 1900); st(['G2', 'D3', 'B3', 'G4'], 45.08, .90, .26, .12, .15, 1900); tune(fiddle, WM, 44.22, .22, q, .1); [put(piano(hz(x), 1.6, .5), 44.2 + .22 * j, .22, -.1 + .03 * j) for j, x in enumerate(['D3', 'A3', 'D4', 'F#4', 'G3', 'B3', 'D4', 'G4'])]; cele([('A5', 0, 1), ('D6', 2, 1)], 44.22, .44, .10, .3)
# 26. artists, actors, engineers, sound men
q = 1.62 / 4; st(['B1', 'F#2', 'D3', 'B3', 'F#4'], 45.98, .80, .28, .10, .1, 2100); st(['A1', 'E2', 'C#3', 'A3', 'E4', 'G4'], 46.79, .80, .32, .08, .1, 2400); tune(horn, [('F#4', 0, .7), ('A4', .75, .25), ('B4', 1, .95), ('A4', 2, .5), ('G4', 2.5, .5), ('E4', 3, .9)], 45.98, .30, q, -.1); cad(45.98, 4, q, .10); [put(bdrum(.30), 45.98 + 2 * q * j) for j in range(2)]; put(rev_cymbal(.9, .30), 46.70); sroll(47.1, 47.58, .03, .13)
# 27. masters of deception
q = .42; put(cymbal(.36, 2.2), 47.6, 1.0, .2); put(timp(hz('D2'), .8), 47.6); st(['D2', 'A2', 'F#3', 'D4', 'A4'], 47.6, .82, .34, .06, .1, 2500); st(['G2', 'D3', 'B3', 'G4', 'D5'], 48.44, .58, .34, .06, .3, 2500); br(WM, 47.6, q, .36, .05, 3000); br([('D3', 0, 1.9), ('G2', 2, 1.4)], 47.6, q, .26, -.3, 1500); [put(bdrum(.36), 47.6 + 2 * q * j) for j in range(2)]
# ... and the plug
ther([('D5', 0, .22), ('A4', .5, .1), ('D4', 1.2, .1), ('A3', 1.62, .22)], 49.10, 1.0, .24, .15, .75, .02); tune(bassoon, [('D3', 0, .22), ('C#3', .26, .22), ('C3', .52, .22), ('B2', .78, .22), ('A#2', 1.04, .22), ('A2', 1.30, .55)], 49.12, .30, 1.0, -.15); [put(pizz(hz(x), vel=.18), 49.25 + .26 * j, 1.0, .2) for j, x in enumerate(['F#4', 'F4', 'E4', 'D#4', 'D4'])]
put(pizz(hz('A2'), vel=.34), 50.88, 1.0, -.1); put(pizz(hz('D2'), vel=.44), 51.06, 1.0, -.1); st(['D3', 'A3', 'F#4'], 51.06, .24, .20, .02, .25, 2200); put(glock(hz('D6'), .9, .13), 51.06, 1.0, .25); put(snr(.10, 7), 51.06, 1.0, .1)
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.0), (49.0, 1.0), (49.3, 1.3), (51.2, 1.3), (51.56, 0.0), (51.6, 0.0)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
OUT = [(-0.3, 4.46, 1), (5.55, 12.68, 1), (15.6, 24.42, 1), (26.5, 27.84, 1), (29.3, 34.72, 1), (36.7, 38.66, 1), (45.98, 51.4, 1)]; bed(air(70, 650), OUT, 0.0050, -0.35); bed(air(90, 1400), OUT, 0.0036, 0.35)   # open air
INS = [(4.46, 5.55, 1), (12.68, 15.6, 1), (24.42, 26.5, 1), (27.84, 29.3, 1), (34.72, 36.7, 1), (38.66, 45.98, 1)]; bed(air(60, 420), INS, 0.0050, 0.1); bed(room(DUR, 34)[:N], INS, 0.0036, -0.2)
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


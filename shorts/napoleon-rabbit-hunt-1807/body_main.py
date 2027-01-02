# ================= NAPOLEON'S RABBIT HUNT: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, in D, the key of the old hunting horn. It has two tunes: a proud hunting call for Napoleon, built only from notes a
# valveless horn can play, and a small hopping figure on plucked strings for the rabbits. The call starts out grand and keeps getting
# interrupted; the hopping figure keeps getting bigger. In the last chase the rabbits have the full orchestra and the horn is running away.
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
def hoof(vel=1.0, seed=1, f=210): r = np.random.default_rng(seed); n = int(0.13 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * r.uniform(.9, 1.1) * t) * np.exp(-t * 55) + 0.5 * filt(r.standard_normal(n), 200, 1700) * np.exp(-t * 60)) * np.minimum(1, t / 0.0015)
def chuff(vel=1.0, seed=1, d=0.24): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 90, 1700) + 0.35 * filt(r.standard_normal(n), 1700, 6000)) * np.minimum(1, t / 0.012) * np.exp(-t * 13)
def rails(d, vel=1.0, seed=6, gap=.60):   # a carriage over jointed track: the rolling, and two pairs of wheels at every joint
    r = np.random.default_rng(seed); n = int(d * SR); x = .55 * low(wheels(d, 1.0, seed), 520)[:n]; a = .08
    while a < d - .3:
        for o, g in ((0, 1.0), (.105, .8), (.30, .55), (.405, .45)):
            q = low(thud(1.0, seed + int(a * 9), 150), 1300) * g * r.uniform(.8, 1.1); i = int((a + o) * SR); m = min(len(q), n - i); (m > 0) and x.__setitem__(slice(i, i + m), x[i:i + m] + .55 * q[:m])
        a += gap * 1.32
    return vel * norm(x)
chuffs = lambda t0, t1, dt, vol, pan=0.0, seed=1: [fx.add(chuff(1.0, seed + j, .20), t0 + j * dt, vol * (1.0 if j % 4 == 0 else .68), pan) for j in range(int((t1 - t0) / dt))]
clop = lambda t0, t1, rate, vol, seed=1, pan=0.0: [fx.add(hoof(1.0, seed + j, 190 + 60 * (j % 2)), t0 + j / rate + .02 * hsh(j, seed), vol * (.7 + .5 * hsh(j, seed + 1)), pan) for j in range(int((t1 - t0) * rate))]

VOW = {'a': ((730, 1180, 2650), (1, .75, .28)), 'e': ((560, 1750, 2600), (1, .7, .3)), 'o': ((520, 900, 2500), (1, .6, .15)), 'i': ((380, 2150, 2900), (1, .7, .35))}
def yell(d=.9, f0=300, vow='a', rough=.3, shape=((0, .82), (.18, 1.12), (.6, 1.06), (1, .72)), seed=1, vel=1.0):   # one man shouting: a buzzing glottis through an open mouth, pitch flung up and falling off
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); c = np.interp(t / d, [a for a, b in shape], [b for a, b in shape]); jit = filt(r.standard_normal(n), None, 28); jit = jit / (np.abs(jit).max() + 1e-9)
    fr = f0 * c * (1 + .025 * np.sin(2 * np.pi * 6.3 * t + seed) * np.clip(t / .2, 0, 1) + .035 * jit); ph = np.cumsum(fr) / SR; s = 2 * (ph % 1) - 1; s = s - .5 * np.sign(s) * (np.abs(s) > .6)
    s = s * (1 + rough * np.sin(np.pi * ph * 2 * .5) ) + (.12 + .25 * rough) * r.standard_normal(n); F, A = VOW[vow]; x = sum(a * filt(s, f * .84, f * 1.19, 2) / (np.sqrt((filt(s, f * .84, f * 1.19, 2) ** 2).mean()) + 1e-9) for f, a in zip(F, A)) + .10 * filt(s, 120, 420)
    e = np.clip(t / .035, 0, 1) * np.clip((d - t) / (.28 * d), 0, 1) ** .8; return vel * norm(x * e)
# real people shouting: parts of public-domain and CC0 recordings (README says whose), cut, and re-pitched a little so that one voice can stand for several men
REC = {k: load(f'voices/{k}.wav') for k in ('shout', 'grunts', 'hups')}
def man(k, a, b, rate=1.0, far=.3, rel=.14):   # recording, from, to, pitch (or from-pitch and to-pitch), distance
    x = REC[k][int(a * SR):int(b * SR)]; r0, r1 = rate if isinstance(rate, tuple) else (rate, rate); n = int(len(x) / ((r0 + r1) / 2)); p = np.cumsum(np.linspace(r0, r1, n)); x = np.interp(p[p < len(x) - 1], np.arange(len(x)), x)
    x = filt(x, 130, 7600 - 4600 * far); w = int(.05 * SR); x = x / (np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'same').max()) + 1e-9); x = np.clip(x, -3.2, 3.2); y = np.zeros(len(x) + int(.2 * SR)); y[:len(x)] += x * seg(len(x), .012, min(rel, len(x) / SR * .5))
    for d, g in ((.047, .20), (.089, .13), (.151, .08)): i = int(d * SR); y[i:i + len(x)] += g * far * filt(x * seg(len(x), .012, rel), 130, 2400)   # off the trees and the wall
    return y
def whipcrack(vel=1.0, seed=2):   # the lash coming round, then the crack
    r = np.random.default_rng(seed); n = int(.55 * SR); t = tt(n); a = .17; x = .16 * filt(r.standard_normal(n), 900, 4200) * np.exp(-((t - .10) / .05) ** 2) + np.where(t >= a, np.exp(-np.maximum(0, t - a) * 130), 0) * filt(r.standard_normal(n), 1100, 11000) * 1.6 + np.where(t >= a + .055, .22 * np.exp(-np.maximum(0, t - a - .055) * 24), 0) * filt(r.standard_normal(n), 500, 3200); return vel * norm(x)
def hop(vel=1.0, seed=1):   # soft feet on turf, and the grass brushed by them
    r = np.random.default_rng(seed); n = int(.13 * SR); t = tt(n); f = r.uniform(85, 150); two = lambda g: np.where(t >= g, np.exp(-np.maximum(0, t - g) * 62), 0); e = two(0) + .7 * two(r.uniform(.022, .045))
    return vel * norm(np.sin(2 * np.pi * f * t) * e + .55 * filt(r.standard_normal(n), 220, 1500) * e + .30 * filt(r.standard_normal(n), 2200, 7500) * np.sin(np.pi * np.clip(t / .11, 0, 1)) ** 2) * np.minimum(1, t / .002)
HOPS = [hop(1.0, 400 + k) for k in range(24)]
def herd(t0, t1, r0, r1, vol, seed=1, wide=.8, grass=.35, at=0.0):   # many rabbits at once: r0 to r1 landings a second, spread across the picture, with the grass moving under them
    r = np.random.default_rng(seed); n = int((t1 - t0 + .3) * SR); y = np.zeros((2, n)); u = 0.0
    while u < t1 - t0:
        k = u / (t1 - t0); u += r.exponential(1 / (r0 + (r1 - r0) * k)); i = int(u * SR); h = HOPS[r.integers(24)]; m = min(len(h), n - i)
        if m <= 0: break
        p = np.clip(at + wide * r.uniform(-1, 1), -1, 1); g = r.uniform(.3, 1) ** 1.5; y[0, i:i + m] += g * np.sqrt((1 - p) / 2) * h[:m]; y[1, i:i + m] += g * np.sqrt((1 + p) / 2) * h[:m]
    t = tt(n); e = np.clip(t / .08, 0, 1) * np.clip((t1 - t0 + .25 - t) / .25, 0, 1); gr = filt(r.standard_normal(n), 1900, 6800) * (.35 + .65 * np.abs(filt(r.standard_normal(n), 3, 16)) / .03).clip(0, 2.2); gr = gr / (np.abs(gr).max() + 1e-9)
    lv = np.sqrt((y ** 2).mean()) + 1e-9; y = y / (lv * 5.5); y += grass * gr * .6; y *= e * (.75 + .25 * np.interp(t, [0, t1 - t0], [r0 / max(r0, r1), r1 / max(r0, r1)]))
    i = int(t0 * SR); m = min(n, fx.y.shape[1] - i); j = max(0, -i); fx.y[:, i + j:i + m] += .74 * vol * y[:, j:m]
def run(t0, t1, men, vol, seed=1, rate=4.4, pan=0.0, hard=0):   # running boots: every man has his own stride
    for k in range(men):
        rt = rate * (1 + .05 * (hsh(k, seed) - .5)); a = t0 + hsh(k, seed + 3) / rt; j = 0
        while a + j / rt < t1: fx.add(low(boot(1.0, seed * 7 + 13 * k + j % 6), 3200 if hard else 1500), a + j / rt, vol * (.75 + .5 * hsh(j + 31 * k, seed)) / men ** .45, np.clip(pan + .55 * (hsh(k, seed + 5) - .5) * 2, -1, 1)); j += 1
def team4(t0, t1, vol, seed=1, pan=0.0, rate=2.5):   # horses at a gallop: three quick beats and a gap, twice over, slightly apart
    for h, off in ((0, 0), (1, .11), (2, .23), (3, .31)):
        a = t0 + off / rate; j = 0
        while a + j / rate < t1:
            for q, g in ((0, .8), (.20, 1), (.40, .9)): fx.add(HF[(h * 3 + j) % 8], a + (j + q) / rate + .008 * hsh(j, h + seed), vol * g * (.8 + .3 * hsh(j + h, seed)), pan + .25 * (h - 1.5) / 1.5)
            j += 1
HF = [hoof(1.0, 90 + k, 150 + 14 * k) for k in range(8)]
def nicker(vel=1.0, seed=4): r = np.random.default_rng(seed); d = .75; n = int(d * SR); t = tt(n); f = 520 * np.interp(t / d, [0, .2, 1], [.8, 1.15, .6]) * (1 + .09 * np.sin(2 * np.pi * 13 * t)); s = 2 * ((np.cumsum(f) / SR) % 1) - 1; return vel * norm(filt(s, 500, 2600, 2) * (.6 + .4 * np.sin(2 * np.pi * 13 * t)) + .2 * filt(r.standard_normal(n), 900, 4000)) * np.sin(np.pi * t / d) ** .5
def latch(vel=1.0, seed=3): a = tkk(1.0, 1100, seed); b = creak(.16, 1.0, 420, seed); n = int(.34 * SR); x = np.zeros(n); x[:min(n, len(a))] += .8 * a[:n]; i = int(.03 * SR); x[i:i + len(b)] += .5 * b[:n - i]; c = low(thud(1.0, seed, 150), 1400); j = int(.15 * SR); m = min(len(c), n - j); x[j:j + m] += .9 * c[:m]; return vel * norm(x)   # a wooden cage front let down on the grass
def munch(t0, t1, rate, vol, seed=1, pan=0.0):   # small teeth on a carrot
    r = np.random.default_rng(seed)
    for j in range(int((t1 - t0) * rate)): n = int(.05 * SR); t = tt(n); fx.add(norm(filt(r.standard_normal(n), 1400, 5200)) * np.exp(-t * 90), t0 + j / rate + .02 * r.random(), vol * r.uniform(.5, 1), pan)
def squeak(vel=1.0, seed=1, f=2100): n = int(.09 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(f * (1 + .25 * np.sin(np.pi * t / .09))) / SR)) * np.sin(np.pi * t / .09)
def cannon(vel=1.0, seed=5): r = np.random.default_rng(seed); n = int(1.5 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(38 * (1 + 1.6 * np.exp(-t * 16))) / SR) * np.exp(-t * 3.4) + .5 * filt(r.standard_normal(n), 40, 420) * np.exp(-t * 4.2))
BUNNY = .85   # the first version's voices, kept under the real shouts: they stand for the rabbits
Y = lambda a, d, f, v, pan=0.0, vow='a', rough=.3, seed=1, shape=((0, .82), (.18, 1.12), (.6, 1.06), (1, .72)): fx.add(low(yell(d, f, vow, rough, shape, seed), 4200), a, BUNNY * 1.12 * v, pan)
HEY = ((0, .9), (.3, 1.15), (1, .62)); UPS = ((0, .7), (.5, 1.25), (1, 1.05)); DN = ((0, 1.25), (.25, 1.2), (1, .55))
tw = lambda t0, t1, vol, seed, pan: [fx.add(lark(1.0, .5 + .5 * hsh(j, seed), seed + j), t0 + (t1 - t0) * (j + .6 * hsh(j, seed + 1)) / 3, vol * (.7 + .5 * hsh(j, seed + 2)), pan * (-1) ** j) for j in range(3)]
wsh = lambda t, d, v, pan=0.0, pk=.5: fx.add(shaped(whoosh(d, 1.0), [(0, .08), (d * pk, 1), (d, 0)]), t, v, pan)
cloth = lambda ts, v, seed=60: [fx.add(silk(.2, 1.0, seed + j), a, v, .2 * (-1) ** j) for j, a in enumerate(ts)]
# every shout: when, recording, from, to, pitch, distance, loudness, side. The clearest ones sit in the gaps between the narrator's words
SHOUT = [
  # the opening: Napoleon, the man at his side, Roustam, one behind
  (-.06, 'shout', .17, 1.42, (.90, .84), .10, .046, .0), (.34, 'grunts', 24.72, 25.50, (.96, .92), .35, .026, -.55), (.74, 'grunts', 25.90, 26.40, (.88, .84), .40, .026, .55), (1.06, 'shout', 1.20, 2.20, (.74, .70), .55, .018, .3),
  # the chase
  (5.12, 'shout', .17, 1.15, (.90, .86), .10, .036, .0), (5.62, 'grunts', 21.34, 21.90, .92, .35, .026, .5), (6.14, 'shout', .30, 1.30, (.76, .72), .45, .018, -.5), (6.94, 'grunts', 25.90, 26.40, (.94, .88), .2, .036, .25), (7.34, 'grunts', 3.98, 4.36, .94, .35, .024, -.4),
  # rabbits at their legs, then shooing them off
  (37.20, 'grunts', 17.74, 18.18, .86, .35, .022, -.35), (37.92, 'grunts', 21.34, 21.90, .84, .4, .022, .4),
  (40.40, 'hups', 2.14, 2.56, 1.06, .2, .032, .35), (40.92, 'hups', 1.20, 1.54, .92, .3, .026, -.15), (41.26, 'hups', 6.92, 7.36, 1.08, .3, .028, .4), (41.74, 'hups', 8.06, 8.42, .96, .3, .026, -.3), (42.06, 'hups', .30, .52, 1.04, .2, .030, .35),
  # they turn and run
  (44.56, 'grunts', 24.72, 25.50, (.90, .86), .3, .032, -.5), (44.94, 'shout', .17, 1.60, (.92, .84), .05, .046, .0), (45.56, 'shout', .25, 1.30, (.72, .69), .45, .018, .5), (46.06, 'grunts', 25.90, 26.40, (.86, .82), .3, .028, -.3),
  # into the carriages
  (46.80, 'grunts', 15.90, 16.92, (1.02, .96), .35, .024, .45), (47.50, 'grunts', 21.34, 21.90, .88, .3, .022, -.4), (48.00, 'shout', .17, 1.05, (.80, .74), .25, .038, .25),
  # the last dash
  (60.28, 'grunts', 24.72, 25.50, (.88, .84), .4, .026, .3), (61.00, 'shout', .25, 1.30, (.74, .70), .5, .016, -.25), (61.62, 'shout', .17, 1.10, (.86, .80), .30, .032, .2), (62.46, 'grunts', 25.90, 26.40, (.84, .80), .45, .024, .4)]
for a, k, p, q, rt, far, v, pan in SHOUT: fx.add(man(k, p, q, rt, far), a, .6 * v, pan)
# 1. hook: already running, already yelling
herd(0.0, 1.0, 62, 70, .060, 1); run(0.0, .95, 4, .050, 3, 4.5)
Y(-.05, .78, 330, .060, .0, 'a', .35, 11); Y(.10, .62, 420, .034, -.5, 'a', .2, 12, UPS); Y(.30, .66, 250, .030, .5, 'o', .5, 13); Y(.68, .62, 370, .046, .05, 'a', .3, 14, UPS)
cloth((.05, .32, .6), .016); wsh(.26, .5, .030, .4); wsh(.72, .55, .036, -.3, .4)
fx.add(shaped(whoosh(1.0, 1.0), [(0, .1), (.35, 1), (1.0, .1)]), .84, .040, 0); herd(1.0, 1.55, 15, 9, .050, 5, .6, .5); [fx.add(low(thud(1.0, 9 + j, 60), 260), a, .050, 0) for j, a in enumerate((1.02, 1.32))]; Y(1.0, .6, 190, .026, 0, 'o', .5, 15, DN)
# 2. the plan; 3. the aim that stops
tw(1.7, 3.3, .007, 3, .5); cloth((1.72, 2.3), .016, 70); fx.add(jingle(1.0, 4), 1.9, .008, .3); fx.add(nicker(1.0), 2.5, .007, -.6)
cloth((3.44, 3.66), .020, 74); fx.add(tkk(1.0, 1500, 4), 3.72, .030, .1); fx.add(tkk(1.0, 2300, 5), 3.80, .024, .1)
[fx.add(silk(.09, 1.0, 80 + j), 3.95 + .075 * j, .016, -.5 + .14 * j) for j in range(8)]; herd(3.9, 4.6, 5, 9, .020, 8, .7, .6); cloth((4.36, 4.62), .018, 90); fx.add(tkk(1.0, 1200, 6), 4.62, .018, .1); fx.add(gasp(7), 4.5, .018, 0)
# 4. the chase
herd(5.14, 7.72, 48, 78, .064, 11); run(5.14, 7.7, 5, .050, 12, 4.4); cloth((5.3, 5.8, 6.3, 6.8, 7.3), .014, 95)
Y(5.16, .70, 340, .044, 0, 'a', .35, 21); Y(5.62, .75, 260, .030, -.55, 'o', .45, 22); Y(6.14, .8, 410, .032, .5, 'a', .2, 23, UPS); Y(6.62, .72, 360, .034, .05, 'a', .4, 24, DN); Y(7.20, .62, 300, .046, -.3, 'e', .35, 25); Y(7.36, .50, 430, .030, .4, 'a', .2, 26, UPS)
wsh(5.5, .5, .022, -.4); wsh(6.5, .5, .022, .5)
# 5. the narrator in the park
tw(7.8, 10.0, .008, 15, .5); herd(7.9, 10.0, 3, 3, .010, 16, .8, .3); cloth((7.95, 8.9), .016, 100); fx.add(jingle(1.0, 6), 8.6, .005, .6)
# 6-7. Berthier's study
fx.add(fade(low(room(4.7, 8)[:int(4.7 * SR)], 500), .1, .2), 10.05, .010, 0); [fx.add(tkk(1.0, (1500, 1200)[j % 2], 30), 10.3 + .5 * j, .009, .6) for j in range(9)]
cloth((10.2, 11.2, 12.3), .016, 104); [fx.add(low(boot(1.0, 40 + j), 1400), a, .022, -.1) for j, a in enumerate((10.14, 10.62))]; fx.add(paper(1.0, .2), 11.0, .014, .1); [fx.add(low(tkk(1.0, 900 + 60 * j, 50 + j), 2600), a, .046, p) for j, (a, p) in enumerate(((12.76, -.3), (12.90, 0), (13.05, .3), (13.46, .1), (13.68, .25)))]
cloth((13.2, 13.75), .016, 108); fx.add(slip(.42, 1.0, 9), 13.72, .046, .1) if 'slip' in globals() else fx.add(paper(1.0, .36), 13.72, .046, .1); fx.add(tap(1.0), 14.16, .030, .1)
# 8. the farmyard
herd(14.8, 17.5, 8, 12, .034, 21, .8, .3); fx.add(fade(low(walla(2.6, 41), 1700), .1, .2), 14.86, .012, .2); walkn(14.72, 17.4, 44, .030, .46); fx.add(fade(low(wheels(2.4, 1.0, 9), 700), .2, .3), 14.9, .010, -.6); [fx.add(creak(.2, 1.0, 260 + 40 * j, 12 + j), a, .014, p) for j, (a, p) in enumerate(((15.0, .5), (15.9, .5), (16.7, .4)))]; tw(14.9, 17.3, .006, 25, .6); [fx.add(squeak(1.0, 1, 1900 + 200 * j), a, .005, p) for j, (a, p) in enumerate(((15.4, -.4), (16.3, .3), (17.0, -.2)))]
# 9. everything ready
fx.add(fade(low(walla(1.7, 51), 1500), .1, .2), 17.52, .011, -.3); tw(17.6, 19.2, .006, 31, .5); fx.add(jingle(1.0, 9), 17.9, .008, .4); fx.add(nicker(1.0, 8), 18.55, .008, .6); herd(17.5, 19.3, 6, 6, .016, 24, .7, .2); cloth((17.7, 18.5), .016, 112); [fx.add(creak(.14, 1.0, 380, 20 + j), a, .010, .4) for j, a in enumerate((18.0, 18.9))]
# 10. one mistake: a hand-fed rabbit
munch(19.36, 21.55, 5.2, .032, 3, .25); herd(19.3, 21.6, 5, 5, .014, 26, .7, .2); tw(19.5, 21.5, .005, 33, -.5); cloth((19.5, 20.4), .016, 116)
# 11. tame; 12. wild
herd(21.62, 23.46, 8, 9, .026, 27, .7, .5); munch(21.9, 23.4, 7, .016, 5, -.1); [fx.add(silk(.16, 1.0, 120 + j), 21.72 + .28 * j, .018, .3 * (-1) ** j) for j in range(6)]; fx.add(fade(low(walla(1.7, 55), 1200), .1, .2), 21.66, .005, .5)
fx.add(fade(wind(1.3, 1.0, 9, 420), .1, .1), 23.5, .010, 0); tw(23.5, 24.1, .006, 37, .5); wsh(23.98, .55, .046, .3, .3); herd(24.02, 24.75, 12, 7, .060, 29, .5, .7, .3); fx.add(low(thud(1.0, 5, 90), 500), 24.02, .040, 0)
# 13. the cages come open; 14. nobody leaves
[fx.add(latch(1.0, 60 + j), 24.90 + d, .060 * (.6 + .4 * hsh(j, 4)), np.clip(-.7 + 1.4 * hsh(j, 9), -1, 1)) for j, d in enumerate((0, .28, .1, .42, .02, .36, .2, .5, .6, .55, .7, .62, .75))]; herd(25.3, 26.1, 8, 16, .030, 31, .8, .4)
herd(26.1, 27.0, 10, 2, .030, 33, .8, .4); [fx.add(silk(.08, 1.0, 130 + j), 26.92 + .05 * j, .013, -.6 + .13 * j) for j in range(10)]; fx.add(fade(wind(1.6, 1.0, 11, 400), .2, .2), 26.3, .009, 0); munch(27.44, 27.8, 5, .010, 8, .2)
# 15-16. the rush
herd(27.92, 29.72, 30, 90, .074, 35); [wsh(a - .12, .42, .034, p) for a, p in ((28.5, -.3), (28.95, .3), (29.4, 0))]; [fx.add(low(thud(1.0, 7 + j, 80), 420), a + .28, .034, 0) for j, a in enumerate((28.5, 28.95, 29.4))]; herd(29.72, 31.88, 80, 86, .066, 36); fx.add(fade(low(wind(2.1, 1.0, 4, 300), 300), .1, .2), 29.72, .020, 0)
# 17. confusion
herd(31.88, 34.2, 42, 26, .036, 37, .9); fx.add(fade(low(walla(2.1, 61), 1700), .15, .2), 31.95, .018, 0); cloth((32.1, 32.7, 33.3), .016, 140); [fx.add(low(boot(1.0, 50 + j), 1200), a, .022, p) for j, (a, p) in enumerate(((32.2, -.3), (32.9, .3), (33.5, 0)))]; fx.add(yell(.34, 180, 'o', .1, UPS, 31), 33.34, .016, -.4); fx.add(yell(.30, 210, 'e', .1, UPS, 32), 33.86, .018, .4)
# 18. surrounded
herd(34.2, 37.14, 56, 70, .050, 39, 1.0); fx.add(fade(low(crowd(2.8, 1.0, 9), 1500), .2, .2), 34.26, .010, 0); cloth((34.5, 35.3, 36.1, 36.8), .014, 146)
# 19. legs; 20. refusing
herd(37.14, 38.36, 24, 24, .044, 41, .6, .5); [(wsh(a - .1, .32, .026, p), fx.add(low(soft(1.0, 70 + j), 1100), a + .16, .046, p)) for j, (a, p) in enumerate(((37.34, -.3), (37.66, .3), (37.98, -.1)))]; Y(37.14, .5, 300, .024, -.2, 'e', .3, 41, UPS); Y(37.9, .44, 330, .026, .2, 'a', .3, 42, HEY); cloth((37.2, 37.6, 38.0), .018, 150)
herd(38.36, 40.34, 22, 20, .036, 43, .7, .5); [fx.add(low(soft(1.0, 80 + j), 900), 38.55 + .3 * j, .030, .25 * (-1) ** j) for j in range(6)]; cloth((38.5, 39.0, 39.6), .016, 154); fx.add(squeak(1.0, 3, 1700), 39.15, .006, .3)
# 21. shooing them off; whips land on the lash, and are ignored
herd(40.34, 42.34, 30, 34, .038, 45, .9); [fx.add(whipcrack(1.0, 3 + j), a - .17, .088, p) for j, (a, p) in enumerate(((41.16, .35), (41.96, .35)))]; Y(40.40, .36, 260, .036, .35, 'e', .4, 51, HEY); Y(40.84, .34, 300, .026, -.1, 'e', .3, 52, HEY); Y(41.24, .44, 240, .030, .4, 'a', .5, 53, HEY); Y(41.62, .34, 320, .026, -.3, 'e', .3, 54, HEY); Y(42.02, .34, 270, .034, .35, 'e', .4, 55, HEY); [wsh(a, .3, .016, p) for a, p in ((40.6, -.5), (41.5, -.4))]; [fx.add(low(claps(.3, 1.0, 5 + j, 12), 2400), a, .014, -.3) for j, a in enumerate((40.7, 41.4))]
# 22. they keep coming
herd(42.34, 44.4, 60, 92, .064, 47, 1.0); [wsh(a, .4, .022, p) for a, p in ((42.8, .4), (43.5, -.4))]; fx.add(fade(low(crowd(1.9, 1.0, 12), 1400), .2, .1), 42.4, .008, 0)
# 23. the retreat; 24. the carriage
fx.add(gasp(9), 44.42, .030, 0); cloth((44.62, 44.8, 45.3, 45.8, 46.3), .018, 160); herd(44.4, 46.7, 50, 84, .060, 49, .9); run(45.0, 46.7, 5, .056, 21, 4.4)
Y(44.90, .74, 400, .036, -.45, 'a', .25, 61, UPS); Y(45.02, .80, 330, .048, 0, 'a', .4, 62); Y(45.44, .74, 255, .034, .4, 'o', .5, 63); Y(45.86, .8, 290, .030, .55, 'a', .4, 64); Y(46.1, .62, 380, .034, -.05, 'a', .3, 65, UPS)
herd(46.7, 48.84, 74, 46, .050, 51, .9); run(46.7, 47.55, 3, .052, 23, 4.4); Y(46.66, .74, 350, .040, 0, 'a', .35, 66); Y(46.98, .70, 420, .030, -.5, 'a', .2, 67, UPS); [fx.add(low(boot(1.0, 90 + j), 900), a, .060, 0) for j, a in enumerate((47.72, 48.04, 48.34))]; fx.add(creak(.3, 1.0, 210, 31), 47.72, .020, .1); fx.add(low(rattle(.4, 1.0, 7), 2200), 48.02, .016, .2); fx.add(nicker(1.0, 12), 48.0, .012, .6); Y(48.02, .58, 280, .026, .5, 'a', .4, 68)
# 25. think about that
fx.add(low(slam(1.0), 900), 48.80, .030, .3); tw(48.9, 50.0, .005, 51, .5); herd(48.84, 50.0, 7, 4, .012, 53, .8, .3); cloth((49.0, 49.6), .016, 170); Y(48.86, .6, 330, .010, -.7, 'a', .3, 69)
# 26. the empire map: a flag for every thump
fx.add(fade(low(room(2.4, 9)[:int(2.4 * SR)], 400), .1, .1), 50.02, .008, 0); [(fx.add(tkk(1.0, 1000 + 70 * j, 60 + j), a + .16, .040, -.4 + .13 * j), fx.add(low(thud(1.0, 30 + j, 100), 700), a + .16, .036, -.4 + .13 * j)) for j, a in enumerate((50.25, 50.75, 50.95, 51.1, 51.3, 51.6, 51.85))]; cloth((50.3, 51.2), .016, 174)
# 27. forced to retreat; 28. hungry
herd(52.45, 54.66, 50, 60, .044, 55, .9); run(52.45, 54.6, 3, .044, 27, 4.2); cloth((52.6, 53.2, 53.8), .014, 178); fx.add(fade(low(crowd(2.0, 1.0, 21), 1500), .15, .2), 52.5, .009, 0)
herd(54.66, 56.5, 34, 40, .042, 57, .8, .5); munch(54.9, 56.3, 9, .016, 11, .1); [fx.add(low(soft(1.0, 110 + j), 1200), a, .030, p) for j, (a, p) in enumerate(((54.9, -.3), (55.3, .2), (55.7, -.1), (56.1, .3)))]; fx.add(creak(.22, 1.0, 180, 41), 55.1, .012, 0)
# 29. no enemy army, no battlefield ... rabbits
[run(56.5 + k * .0, 57.64, 1, .0001, 90) for k in range(1)]; [[fx.add(low(boot(1.0, 120 + 7 * j + k), 1500), 56.56 + .27 * j + .018 * hsh(j, k), .030, -.6 + .24 * k) for k in range(6)] for j in range(4)]; [fx.add(jingle(1.0, 30 + j), 56.66 + .27 * j, .006, .3) for j in range(4)]; fx.add(cannon(1.0), 57.70, .070, -.2); fx.add(low(cannon(1.0, 8), 200), 58.04, .040, .5)
tw(58.4, 59.9, .008, 61, .5); munch(58.5, 60.0, 4.4, .030, 13, 0); herd(58.5, 60.0, 6, 9, .022, 59, .8, .4)
# 30. the last chase: coach and four, and everything behind it
team4(60.02, 63.66, .034, 3, 0, 2.5); fx.add(fade(wheels(3.7, 1.0, 21), .05, .1), 59.98, .050, .1); [fx.add(low(rattle(.3, 1.0, 40 + j), 3000), 60.1 + .36 * j, .016, .3 * (-1) ** j) for j in range(10)]; [fx.add(jingle(1.0, 50 + j), 60.05 + .4 * j, .012, .3 * (-1) ** j) for j in range(9)]; herd(60.02, 63.62, 64, 104, .060, 61, 1.0)
[fx.add(whipcrack(1.0, 9 + j), a, .050, .2) for j, a in enumerate((60.5, 62.1))]; Y(60.28, .8, 300, .034, .3, 'a', .4, 71); Y(61.18, .7, 250, .030, -.1, 'e', .5, 72, HEY); Y(61.56, .8, 390, .028, .4, 'a', .2, 73, UPS); Y(62.24, .76, 330, .030, .2, 'a', .4, 74); Y(62.98, .7, 280, .034, -.1, 'a', .5, 75, DN); cloth((60.3, 61.1, 61.9, 62.7), .014, 190)
# 31. the hat
fx.add(fade(wind(1.6, 1.0, 14, 380), .1, .4), 63.66, .010, 0); tw(63.7, 64.9, .007, 71, .5); fx.add(squeak(1.0, 5, 2200), 64.18, .016, 0); herd(63.62, 64.6, 8, 3, .018, 63, .8, .4); munch(64.5, 65.2, 5, .016, 15, 0)
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.0), (65.2, 1.0), (65.4, 0.3)]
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

def nhorn(f, d, v=.2, mute=1.0):   # a natural hunting horn: round, brassy when pushed, a little late to speak
    n = int((d + .12) * SR); t = tt(n); fr = f * (1 - .035 * np.exp(-t / .022)) * (1 + .003 * np.sin(2 * np.pi * 4.8 * t) * np.clip((t - .25) / .3, 0, 1)); ph = 2 * np.pi * np.cumsum(fr) / SR; b = (.45 + .55 * np.exp(-t / .10)) * mute
    x = sum(np.sin(k * ph + .2 * k) * a * b ** (k * .30) for k, a in ((1, 1), (2, .85), (3, .62), (4, .42), (5, .28), (6, .18), (7, .11), (8, .07))); return v * norm(x) * seg(n, .022, .12)
def cemb(f, d=1.1, v=.2):   # a harpsichord: two plucked strings an octave apart and the click of the jack
    x = pluck(f, d, .92, .9950); y = pluck(f * 2.002, d, .95, .992)[:len(x)]; x = x + .55 * np.pad(y, (0, len(x) - len(y))); n = len(x); x = filt(x, 140, 9500, 2) + .05 * filt(np.random.default_rng(3).standard_normal(n), 2500, 8000) * np.exp(-tt(n) * 260); return v * norm(x) * seg(n, .001, .10)
def snr(vel=1.0, seed=1, d=.16): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(.8 * filt(r.standard_normal(n), 900, 8500) * np.exp(-t * 26) + .7 * np.sin(2 * np.pi * np.cumsum(205 * (1 + .4 * np.exp(-t * 60))) / SR) * np.exp(-t * 24))
H = lambda seq, t0, bt, v=.24, pan=-.2, mute=1.0: [put(nhorn(hz(a), d * bt, v, mute), t0 + b * bt, 1.0, pan) for a, b, d in seq]
H2 = lambda seq, t0, bt, v=.24: (H(seq, t0, bt, v, -.3), H([(HARM.get(a, a), b, d) for a, b, d in seq], t0 + .008, bt, v * .75, .3))
HARM = {'D5': 'A4', 'A4': 'F#4', 'F#4': 'D4', 'E4': 'A3', 'D4': 'A3', 'F4': 'D4', 'C#5': 'A4', 'G4': 'E4', 'A3': 'A3', 'F#5': 'D5', 'E5': 'A4', 'F5': 'D5'}
cb = lambda seq, t0, bt, v=.2, pan=.15: [put(cemb(hz(a), max(.5, d * bt * 1.6), v), t0 + b * bt, 1.0, pan) for a, b, d in seq]
cbc = lambda ch, t, v=.14, d=.8, dt=.012: [put(cemb(hz(a), d, v), t + dt * j, 1.0, -.1 + .08 * j) for j, a in enumerate(ch)]
pz2 = lambda seq, t0, bt, v=.28, pan=.1: [put(pizz(hz(a), vel=v * g), t0 + b * bt, 1.0, pan) for a, b, g in seq]
cele = lambda seq, t0, bt, v=.2, pan=.12: [put(celesta(hz(a), max(.8, d * bt * 1.8), v), t0 + b * bt, 1.0, pan) for a, b, d in seq]
def hunt(t0, t1, roots, e=.13, v=.24, full=1.0, grow=0.0, minor=True):   # the chase engine, in 6/8: low strings, galloping blocks, drums. e = one eighth note
    N8 = int(round((t1 - t0) / e)); pat = (0, 12, 7, 12, 7, 12)
    for j in range(N8):
        r = roots[min(len(roots) - 1, j * len(roots) // N8)]; a = t0 + j * e; g = (1 + grow * j / N8) * (1.15 if j % 3 == 0 else .72); put(filt(strings([hz(r) * 2 ** (pat[j % 6] / 12)], e * 1.4, 1.0, .010, .06, 1900), 45, 3600), a, v * g, .12 * (-1) ** j)
        if j % 3 == 0: put(timp(hz(r) if hz(r) < 90 else hz(r) / 2, .42 * full * (1 + grow * j / N8), .5), a); put(woodblock(.07 * full, 640), a, 1.0, -.3)
        if j % 3 == 2: put(woodblock(.045 * full, 840), a, 1.0, .3)
        if j % 6 == 3: put(snr(.10 * full, 30 + j, .10), a, 1.0, .1)
        if full > .8 and j % 3: put(snr(.028, 90 + j, .05), a, 1.0, .15)
# tune one, the hunting call (eighth notes)
CALL = [('D4', 0, 1.8), ('A3', 2, .9), ('D4', 3, .9), ('E4', 4, .9), ('F#4', 5, .9), ('A4', 6, 2.7), ('F#4', 9, .9), ('E4', 10, .9), ('D4', 11, .9), ('A4', 12, 2.8)]
# tune two, the rabbits' figure: hop, hop, hop-skip-and-a-jump
HOPF = [('A4', 0, 1), ('D5', 2, .8), ('B4', 3, 1), ('E5', 5, .8), ('C#5', 6, 1), ('D5', 7, .7), ('E5', 8, .8), ('F#5', 9, 1)]
HOPM = [('A4', 0, 1), ('D5', 2, .8), ('A#4', 3, 1), ('E5', 5, .8), ('C#5', 6, 1), ('D5', 7, .7), ('E5', 8, .8), ('F5', 9, 1)]
# the scurry: the rabbits' figure filled in, for fast fiddles
SCUR = [('D5', 0, .9), ('E5', 1, .9), ('F5', 2, .9), ('A5', 3, 1.8), ('F5', 5, .9), ('E5', 6, .9), ('D5', 7, .9), ('C#5', 8, .9), ('E5', 9, 1.8), ('A4', 11, .9), ('A#4', 12, .9), ('C5', 13, .9), ('D5', 14, .9), ('F5', 15, 1.8), ('D5', 17, .9), ('C#5', 18, .9), ('B4', 19, .9), ('A4', 20, .9), ('D5', 21, 2.6)]
SCU2 = [(a.replace('F5', 'F#5').replace('A#4', 'B4').replace('C5', 'C#5'), b, d) for a, b, d in SCUR]
wv = lambda seq, k=1: [(a, b, k) for a, b, d in seq]
# 1. hook: in the middle of it
hunt(0.0, .92, ['D2', 'D2', 'A#1'], .115, .30, 1.15); put(cymbal(.40, 1.6), 0, 1.0, .2); put(timp(hz('D2'), 1.0), 0); br([('D4', 0, 1.6), ('F4', 2, .9), ('A4', 3, 2.6), ('G#4', 6, 1.8)], 0, .115, .30, -.2, 3000); fids(cut(SCUR, 0, 8), 0, .115, .15, -5)
put(rev_cymbal(.5, .18), .42); st(['D2', 'A2', 'F3', 'G#3'], .92, .5, .26, .01, .2, 1300); put(boom(1.2, 1.0), .92, .34); [put(pizz(hz(x), vel=.20), 1.10 + .12 * j, 1.0, -.3 + .2 * j) for j, x in enumerate(('A5', 'F5', 'D5', 'A4'))]
# 2. the plan: trumpets of the mind, on a harpsichord and a very proud horn
e = 1.72 / 12; put(timp(hz('D2'), .8), 1.60); put(cymbal(.20, 1.3), 1.60, 1.0, .2); H2(cut(CALL, 0, 12), 1.60, e, .27); [cbc(c, 1.60 + 3 * e * j, .11) for j, c in enumerate((['D3', 'A3', 'D4', 'F#4'], ['D3', 'A3', 'D4', 'F#4'], ['A2', 'A3', 'C#4', 'E4'], ['A2', 'A3', 'C#4', 'G4']))]; st(['D3', 'F#3', 'A3'], 1.60, .8, .16, .03, .1, 1900); st(['A2', 'E3', 'A3', 'C#4'], 2.46, .8, .16, .03, .1, 1900)
# 3. the aim ... the ears
creep(3.36, 4, .25, ['D2', 'D2', 'A1', 'A1'], .30); H([('D4', 0, .9), ('A3', 2, .5)], 3.40, .13, .12); pz2(HOPF[:5], 3.94, .085, .22); put(tremolo(['A4', 'E5'], .7, .10, 11, 2600, .12, .1), 4.34); put(wah('D4', 'C4', 4.44, .5, .24) or np.zeros(8), 4.4); put(rev_cymbal(.5, .30), 4.66)
# 4. the chase
e = .129; hunt(5.14, 7.72, ['D2', 'D2', 'A#1', 'A#1', 'D2', 'G1', 'A1'], e, .27, 1.0, .15); put(cymbal(.34, 1.8), 5.14, 1.0, .2); put(timp(hz('D2'), .9), 5.14); fids(cut(SCUR, 0, 20), 5.14, e, .16, -5); br([('D4', 0, 2.6), ('F4', 3, 2.6), ('F4', 6, 1.8), ('D4', 8, .9), ('G4', 9, 2.6), ('F4', 12, 1.8), ('E4', 14, .9), ('C#4', 15, 2.6)], 5.14, e, .20, -.2, 2400)
# 5. the strange incident: a small salon
q = 2.33 / 12; [cbc(c, 7.72 + 3 * q * j, .10) for j, c in enumerate((['D3', 'A3', 'D4'], ['B2', 'F#3', 'D4'], ['G2', 'G3', 'B3'], ['A2', 'E3', 'C#4']))]; tune(bassoon, [('D3', 0, 1.8), ('F#3', 2, .9), ('A3', 3, 1.8), ('F#3', 5, .9), ('G3', 6, .9), ('F#3', 7, .9), ('E3', 8, .9), ('A3', 9, 1.8)], 7.72, .22, q, -.2); pz2(cut(HOPF, 0, 9), 8.3, q, .16); put(timp(hz('D2'), .5), 7.74)
# 6. the chief of staff: a self-important little march
q = 2.9 / 8; [put(tuba(hz(x), q * .7, .24), 10.05 + q * j, 1.0, -.2) for j, x in enumerate(['D2', 'A1', 'D2', 'A1', 'G1', 'D2', 'A1', 'A1'])]; [put(snr(.05 if k else .08, 40 + 4 * j + k, .09), 10.05 + q * (j + (0, .5, .75)[k]), 1.0, .2) for j in range(8) for k in range(3)]; tune(bassoon, [('D3', 0, .7), ('D3', .75, .2), ('F#3', 1, .9), ('A3', 2, .7), ('F#3', 2.75, .2), ('D3', 3, .9), ('B3', 4, .7), ('A3', 4.75, .2), ('G3', 5, .45), ('F#3', 5.5, .45), ('E3', 6, 1.4)], 10.05, .27, q, .15); H([('A4', 3.5, .2), ('A4', 3.75, .2), ('D5', 4, .9), ('A4', 6, .2), ('A4', 6.25, .2), ('A4', 6.5, .9)], 10.05, q, .13)
# 7. the plan on paper: a hop for every piece
[put(pizz(hz(x), vel=.32), a, 1.0, p) for x, a, p in (('D4', 12.76, -.3), ('F#4', 12.90, 0), ('A4', 13.05, .3), ('D5', 13.46, .1), ('E5', 13.68, .25))]; q = .23; creep(12.98, 8, q, ['D2', 'D2', 'G2', 'A2'], .26, .05); hrp(['A4', 'B4', 'C#5', 'E5', 'F#5', 'A5'], 13.76, .07, .15); H([('A3', 0, .9), ('D4', 1, .9), ('E4', 2, .9), ('F#4', 3, 1.4)], 14.10, .15, .14)
# 8. the farms: a country jig
e = 2.68 / 18; [(put(ub(hz(b), .3, .34), 14.82 + 3 * e * j), put(brush(.09), 14.82 + 3 * e * j + 2 * e, 1.0, .25), stab(['A3', 'D4', 'F#4'] if b[0] in 'DB' else ['B3', 'D4', 'G4'] if b[0] == 'G' else ['A3', 'C#4', 'E4'], 14.82 + 3 * e * j + 2 * e, .10)) for j, b in enumerate(['D2', 'D2', 'G2', 'D2', 'G2', 'A1'])]
JIG = [('F#4', 0, .9), ('E4', 1, .9), ('F#4', 2, .9), ('A4', 3, 1.8), ('D5', 5, .9), ('B4', 6, .9), ('A4', 7, .9), ('G4', 8, .9), ('F#4', 9, 1.8), ('D4', 11, .9), ('G4', 12, .9), ('A4', 13, .9), ('B4', 14, .9), ('C#5', 15, .9), ('B4', 16, .9), ('E5', 17, .9)]; fids(JIG, 14.82, e, .17, -5); tune(recorder, JIG[6:], 14.82, .08, e, -.3)
# 9. everything seemed ready: the call, whole and shining
e = 1.72 / 13; H2(CALL, 17.52, e, .25); put(timp(hz('D2'), .7), 17.52); put(cymbal(.18, 1.2), 17.52, 1.0, .2); st(['D3', 'F#3', 'A3'], 17.52, .75, .18, .03, .1, 2000); st(['G2', 'D3', 'B3'], 18.30, .4, .18, .03, .1, 2000); st(['A2', 'E3', 'C#4', 'G4'], 18.70, .46, .20, .03, .08, 2200); [put(snr(.05, 200 + j, .07), 18.72 + .055 * j, .6 + .05 * j, .1) for j in range(8)]
# 10. but: one mistake
put(pizz(hz('D2'), vel=.40), 19.31); tune(bassoon, [('G#3', 0, .4), ('G3', .5, .4), ('F3', 1, .4), ('E3', 1.5, .4), ('D#3', 2, 1.1)], 19.34, .26, .36, -.2); pz2([('A4', 0, 1), ('D5', 1.5, .8), ('G#4', 2, 1), ('D5', 3.5, .8)], 19.34, .22, .24); wah('F4', 'E4', 20.58, .34, .26); wah('D#4', 'D4', 20.98, .56, .26); put(timp(hz('G#1'), .5), 20.58)
# 11. tame: a lullaby
q = 1.84 / 6; put(pad(['D3', 'A3', 'F#4'], 1.7, .8, .15, .3), 21.62, .26); cele([('F#5', 0, .9), ('A5', 1, .45), ('G5', 1.5, .45), ('F#5', 2, .9), ('D5', 3, .9), ('E5', 4, .45), ('F#5', 4.5, .45), ('A5', 5, .9)], 21.64, q, .22); [put(harp(hz(x), 1.0, .12), 21.62 + q * j, 1.0, -.2) for j, x in enumerate(['D3', 'A3', 'F#4', 'G3', 'D4', 'A3'])]
# 12. wild: gone
put(tremolo(['D3', 'A3', 'F4'], .55, .16, 13, 1700, .1, .05), 23.48); fids([(x, j, .9) for j, x in enumerate(['D5', 'E5', 'F5', 'G5', 'A5', 'B5', 'C#6', 'D6'])], 24.00, .05, .17, -5); put(timp(hz('D2'), .7), 24.02); put(cymbal(.12, .8), 24.4, 1.0, .4)
# 13. the cages
put(timp(hz('D2'), .6), 24.90); [put(timp(hz('D2'), .14 + .02 * j, .3), 24.92 + .075 * j) for j in range(14)]; st(['D3', 'A3', 'D4'], 24.90, 1.05, .18, .3, .1, 1700); [put(pizz(hz(x), vel=.24), 24.92 + d, 1.0, -.5 + .1 * j) for j, (x, d) in enumerate(zip(['D4', 'A4', 'F#4', 'D5', 'A4', 'E5', 'F#5', 'A5'], (0, .1, .2, .28, .42, .5, .62, .75)))]; H([('A4', 0, .9), ('D5', 1, 1.6)], 25.54, .16, .20)
# 14. nobody runs: one held breath
put(tremolo(['A5', 'E6'], 1.5, .07, 9, 5200, .2, .2), 26.16); pz2([('D4', 0, 1), ('D4', 3, .7), ('D4', 6, .5)], 26.20, .17, .26); put(wah('A3', 'G#3', 27.14, .5, .18) or np.zeros(8), 27.1); [put(pizz(hz(x), vel=.16), 26.94 + .06 * j, 1.0, -.5 + .14 * j) for j, x in enumerate(['E5', 'F5', 'G5', 'A5', 'A#5', 'C6'])]; put(boom(1.0, 1.0), 27.50, .16)
# 15-16. and here they come
e = 3.96 / 30; hunt(27.90, 29.72 + .02, ['D2', 'D2', 'D2', 'A#1'], e, .18, .6, .6); pz2(wv(HOPM), 27.9, e, .24); put(riser(1.6, .25, 200, 3000), 28.1, .12); hunt(29.74, 31.84, ['D2', 'D2', 'A#1', 'G1', 'A1'], e, .25, .95, .25); put(cymbal(.26, 1.6), 29.74, 1.0, .2); fids(cut(SCUR, 0, 16), 29.74, e, .14, -5); H([('D4', 0, 1.8), ('A3', 2, .9), ('D4', 3, .9), ('E4', 4, .9), ('F4', 5, .9), ('A4', 6, 2.7), ('G4', 9, .9), ('F4', 10, .9), ('E4', 11, .9), ('A4', 12, 2.5)], 29.74, e, .20)
# 17. confused
creep(31.90, 8, .28, ['D2', 'C#2', 'C2', 'B1'], .30, .08); tune(clar, [('A4', 0, .5), ('D5', 1, .5), ('G#4', 2, .5), ('C#5', 3, 1.2)], 32.02, .18, .28, .2); tune(bassoon, [('F3', 4.5, .5), ('G#3', 5.2, .5), ('B3', 6, 1.3)], 31.96, .24, .28, -.2)
# 18. surrounded: the figure goes round and round
e = 2.9 / 24; ost(34.22, 37.10, ['D2', 'D#2', 'E2', 'F2'], e, .17, .5); [pz2(wv([(a, b, 1) for a, b, d in HOPM[:5]]), 34.22 + 6 * e * k, e, .20 + .02 * k, (-.5, .5, -.5, .5)[k]) for k in range(4)]; put(tremolo(['D4', 'F4', 'G#4'], 2.6, .15, 12, 2200, 1.6, .1), 34.4); put(timp(hz('D2'), .6), 34.22); put(timp(hz('F2'), .6), 36.4); put(rev_cymbal(.6, .16), 36.52)
# 19-20. ankles, and a flat refusal
e = .15; pz2([('D5', 0, 1), ('A4', 1, .7), ('E5', 2, 1), ('A4', 3, .7), ('F5', 4, 1), ('A4', 5, .7), ('G5', 6, 1)], 37.18, e, .28); [put(ub(hz(x), .3, .34), 37.18 + 2 * e * j) for j, x in enumerate(['D2', 'A1', 'D2', 'A1'])]
q = .33; [put(tuba(hz(x), q * .6, .30), 38.40 + q * j, 1.0, -.2) for j, x in enumerate(['D2', 'D2', 'D2', 'A#1', 'A1', 'D2'])]; tune(bassoon, [('D3', 0, .45), ('D3', .5, .45), ('D3', 1, .9), ('D3', 2, .45), ('C#3', 2.5, .45), ('D3', 3, .9), ('D3', 4.4, .5)], 38.40, .28, q, .2); [put(woodblock(.07, 900), 38.40 + q * (j + .5), 1.0, .3) for j in range(5)]
# 21. the men try everything
q = .25; [put(snr(.11 if j % 4 == 0 else .05, 50 + j, .10), 40.36 + q / 2 * j, 1.0, .15) for j in range(16)]; br([('D4', 0, .4), ('D4', .75, .2), ('F4', 1, .9), ('A4', 3.2, .9), ('G4', 4.6, .4), ('F4', 5.2, .4), ('D4', 6.4, .9)], 40.36, q, .24, -.2, 2600); [put(timp(hz(x), .55), 40.36 + 4 * q * j) for j, x in enumerate(['D2', 'A1'])]; ost(40.36, 42.3, ['D2', 'D2', 'G2', 'A2'], q / 2, .12)
# 22. and they keep coming
e = 2.0 / 16; hunt(42.36, 44.36, ['D2', 'D#2', 'E2', 'F2', 'G2', 'A2'], e, .20, .7, .7); fids([(x, j, .9) for j, x in enumerate(['D5', 'E5', 'F5', 'D5', 'E5', 'F5', 'F5', 'G5', 'G#5', 'F5', 'G5', 'G#5', 'A5', 'A#5', 'A5', 'C#6'])], 42.36, e, .13, -5); put(riser(1.9, .25, 200, 4200), 42.44, .12)
# 23-24. the retreat: the horn call, in a hurry, in the wrong key, going the other way
e = 4.3 / 34; put(cymbal(.36, 1.8), 44.46, 1.0, .2); hunt(44.46, 48.76, ['D2', 'D2', 'A#1', 'A#1', 'G1', 'A1', 'D2', 'D2', 'A#1', 'G1', 'A1', 'A1'], e, .26, 1.0, .1); fids(SCUR, 44.46, e, .15, -5); fids(cut([(a, b, d) for a, b, d in SCUR], 0, 10), 44.46 + 24 * e, e, .15, -5); H2([('A4', 0, 2.6), ('F4', 3, .9), ('E4', 4, .9), ('D4', 5, .9), ('A4', 6, 2.6), ('D5', 9, 2.4), ('A4', 12, .9), ('F4', 13, .9), ('E4', 14, .9), ('D4', 15, 2.4), ('A4', 18, 2.6), ('G4', 21, 1.8), ('E4', 23, .9), ('F4', 24, 2.6), ('E4', 27, .9), ('D4', 28, .9), ('C#5', 30, 2.8)], 44.46, e, .19); put(timp(hz('D2'), 1.0), 48.80); st(['D2', 'A2', 'D3', 'F3'], 48.80, .10, .26, .008, .18, 2200)
# 25. think about that
cbc(['D3', 'A3', 'F4', 'C5'], 49.02, .14, 1.4, .05); cbc(['A#2', 'F3', 'D4', 'A4'], 49.56, .12, 1.0, .05); put(pad(['D3', 'A3', 'F4'], 1.1, .8, .1, .2), 48.96, .20)
# 26. the conqueror, in full
q = 2.4 / 6; put(timp(hz('D2'), .9), 50.04); put(cymbal(.30, 2.0), 50.04, 1.0, .2); [st(c, 50.04 + 2 * q * j, 2 * q * .9, .30, .03, .15, 2400) for j, c in enumerate((['D2', 'A2', 'D3', 'F#3', 'D4'], ['G2', 'D3', 'G3', 'B3', 'D4'], ['A2', 'E3', 'A3', 'C#4', 'E4']))]; br([('D4', 0, .9), ('A4', 1, 1.4), ('F#4', 2.5, .45), ('G4', 3, .9), ('B4', 4, .9), ('A4', 5, .9)], 50.04, q, .34, -.15, 3000); H2([('D4', 0, .45), ('D4', .5, .2), ('D4', .75, .2), ('A4', 1, 1.8), ('D5', 3, 1.8), ('E5', 5, .9)], 50.04, q, .20); [put(timp(hz('A1'), .3 + .03 * j, .35), 51.64 + .1 * j) for j in range(8)]
# 27. ... reportedly forced to retreat
[put(wah(a, b, t, d, .30) or np.zeros(8), t) for a, b, t, d in (('D4', 'C#4', 52.50, .42), ('C4', 'B3', 52.98, .42), ('A#3', 'A3', 53.46, .42), ('G#3', 'D3', 53.96, .66))]; creep(52.48, 8, .27, ['D2', 'C2', 'A#1', 'A1'], .30, .07); pz2(wv(HOPM[:6]), 53.2, .12, .18, .3)
# 28. hungry rabbits: their tune, pleased with itself
e = 1.8 / 12; pz2(wv(HOPF), 54.68, e, .28); cele([(a, b, d) for a, b, d in HOPF], 54.68, e, .13); [put(ub(hz(x), .3, .32), 54.68 + 3 * e * j) for j, x in enumerate(['D2', 'G1', 'A1', 'D2'])]; tune(bassoon, [('D3', 9.6, .8), ('A2', 10.6, .8)], 54.68, .24, e, -.2)
# 29. no enemy army (fife and drum, cut off) ... no battlefield (a distant gun) ... rabbits
q = .27; [put(snr(.14 if j % 4 == 0 else .07, 60 + j, .10), 56.54 + q / 4 * j, 1.0, .1) for j in range(16)]; tune(recorder, [('D5', 0, .45), ('F#5', .5, .2), ('A5', .75, .2), ('D6', 1, .9), ('A5', 2, .45), ('F#5', 2.5, .2), ('E5', 2.75, .2), ('D5', 3, .9)], 56.54, .22, q, -.2); [put(bdrum(.34), 56.54 + q * j) for j in range(4)]; put(pad(['D2', 'A2', 'C3'], .6, .9, .05, .1), 57.70, .28)
pz2([('D4', 0, 1), ('A4', 2, .8), ('D4', 6, 1), ('A4', 8, .8)], 58.92, .12, .22)
# 30. the last chase, in the major: it is the rabbits' tune now
e = 3.6 / 30; put(cymbal(.44, 2.0), 60.04, 1.0, .2); put(timp(hz('D2'), 1.0), 60.04); hunt(60.04, 63.64, ['D2', 'D2', 'G1', 'A1', 'D2', 'B1', 'G1', 'G1', 'A1', 'A1'], e, .28, 1.15, .15); fids(SCU2, 60.04, e, .18, -5); fids(cut([(a, b, d) for a, b, d in SCU2], 0, 6), 60.04 + 24 * e, e, .18, -5); br([('D4', 0, 2.6), ('F#4', 3, 2.6), ('G4', 6, 2.6), ('E4', 9, 2.6), ('F#4', 12, 2.6), ('D4', 15, 2.6), ('G4', 18, 2.6), ('B4', 21, 2.6), ('A4', 24, 2.6), ('C#5', 27, 2.6)], 60.04, e, .26, -.2, 2800); H2([('A4', 0, .9), ('D5', 2, .9), ('A4', 6, .9), ('D5', 8, .9), ('F#5', 12, 2.6), ('E5', 15, .9), ('D5', 16, .9), ('A4', 17, .9), ('D5', 24, .9), ('D5', 25, .9), ('D5', 26, .9), ('E5', 27, 2.4)], 60.04, e, .18); [put(glock(hz(x), .7, .09), 60.04 + 3 * e * j, 1.0, .3) for j, x in enumerate(['D6', 'F#6', 'D6', 'E6', 'F#6', 'D6', 'B5', 'D6', 'C#6', 'E6'])]
# 31. a hat, and a full stop
put(timp(hz('D2'), 1.0), 63.66); put(cymbal(.24, 1.5), 63.66, 1.0, .2); st(['D2', 'A2', 'D3', 'F#3', 'D4'], 63.66, .16, .32, .008, .25, 2400); br([('D4', 0, .9), ('F#4', 0, .9), ('A4', 0, .9)], 63.66, .2, .22, 0, 2800); pz2([('A4', 0, 1), ('D5', 1, 1), ('F#5', 2, 1)], 64.02, .11, .26); put(pizz(hz('D2'), vel=.46), 64.56); put(pizz(hz('D3'), vel=.34), 64.56); put(pizz(hz('D5'), vel=.24), 64.56); put(glock(hz('D6'), 1.0, .10), 64.56, 1.0, .2)
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.0), (65.4, 1.0)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
OUT = [(-0.3, 10.05, 1), (14.8, 50.02, 1), (52.45, 66, 1)]; bed(air(70, 650), OUT, 0.0050, -0.35); bed(air(90, 1400), OUT, 0.0040, 0.35)   # open air over the park
INS = [(10.05, 14.8, 1), (50.02, 52.45, 1)]; bed(air(60, 420), INS, 0.0050, 0.1); bed(room(DUR, 34)[:N], INS, 0.0040, -0.2)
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
fo = int(0.25 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')


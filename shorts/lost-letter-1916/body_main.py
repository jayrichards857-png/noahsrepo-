# ================= THE LETTER FROM BATH: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, in F. It grows out of one short call in the style of a mail coachman's post horn, built only from the notes such a
# horn can play. The call sets off in 1916 on horn and parlour piano, is handed from one decade's sound to the next while the letter lies
# under the floor, and comes out in 2021 on a soft synthesizer. When the letter is read at last, old and new play it together.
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

def fire(d, vel=1.0, seed=3):   # a small coal fire: a soft roar and dry ticks
    r = np.random.default_rng(seed); n = int(d * SR); x = .5 * filt(r.standard_normal(n), 60, 420)
    for k in range(int(d * 9)): i = int(r.uniform(0, max(.01, d - .05)) * SR); m = min(int(.03 * SR), n - i); x[i:i + m] += r.uniform(.2, 1.1) * filt(r.standard_normal(int(.03 * SR)), 900, 6000)[:m] * np.exp(-tt(m) * 170)
    return vel * norm(x)
def brassflap(vel=1.0, seed=4):   # the sprung brass flap of a letterbox snapping shut, and its little rattle
    r = np.random.default_rng(seed); n = int(.5 * SR); t = tt(n); hit = lambda a, g: np.where(t >= a, g * np.exp(-np.maximum(0, t - a) * 46), 0) * (np.sin(2 * np.pi * 1420 * t) + .7 * np.sin(2 * np.pi * 2310 * t) + .4 * np.sin(2 * np.pi * 3770 * t)) + np.where(t >= a, g * np.exp(-np.maximum(0, t - a) * 120), 0) * filt(r.standard_normal(n), 500, 5200) * 1.2
    return vel * norm(sum(hit(a, g) for a, g in ((0, 1), (.055, .5), (.098, .26), (.13, .13))))
def hinge(d=.16, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(760 + 420 * t / d + 30 * np.sin(2 * np.pi * 60 * t)) / SR)) * np.sin(np.pi * t / d) ** .7
def slip(d, vel=1.0, seed=5, lo=900, hi=5200): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), lo, hi) * (.55 + .45 * np.sin(2 * np.pi * 7 * t + 1))) * np.sin(np.pi * t / d) ** .6   # paper sliding through a slot
def land(vel=1.0, seed=6): a = thud(1.0, seed, 190); b = paper(1.0, .16); n = max(len(a), len(b)); x = np.zeros(n); x[:len(a)] += .6 * low(a, 900); x[:len(b)] += .8 * b; return vel * norm(x)   # an envelope dropping on a pile
def tbell2(vel=1.0): n = int(.9 * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((1568, 1, 5), (2370, .6, 7), (3920, .35, 11), (784, .3, 4))))   # the tram driver's foot gong
def tramr(d, vel=1.0, seed=3): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 60, 520) * (.8 + .2 * np.sin(2 * np.pi * 5 * t)) + .18 * np.sin(2 * np.pi * (168 + 10 * t) * t) + .12 * filt(r.standard_normal(n), 1400, 3000) * np.abs(np.sin(2 * np.pi * 2.1 * t)) ** 8)
def achoo(vel=1.0, seed=7): r = np.random.default_rng(seed); n = int(.62 * SR); t = tt(n); e = np.interp(t, [0, .14, .22, .25, .30, .46, .62], [0, .28, .05, 1, .7, .12, 0]); return vel * norm(filt(r.standard_normal(n), 800, 5200) * e + .35 * filt(r.standard_normal(n), 250, 900) * e * (t > .22))
tw = lambda t0, t1, vol, seed, pan: [fx.add(lark(1.0, .5 + .5 * hsh(j, seed), seed + j), t0 + (t1 - t0) * (j + .6 * hsh(j, seed + 1)) / 3, vol * (.7 + .5 * hsh(j, seed + 2)), pan * (-1) ** j) for j in range(3)]
shoe = lambda t0, t1, dt, vol, seed=1, pan=0.0, f=2200: [fx.add(low(soft(1.0, seed + j), f), t0 + dt * j, vol * (.8 + .4 * hsh(j, seed)), pan + .06 * (-1) ** j) for j in range(int((t1 - t0) / dt) + 1)]
tick = lambda t0, t1, dt, vol, pan=0.0, f=(1900, 1500), seed=5: [fx.add(tkk(1.0, f[j % 2], seed + j), t0 + dt * j, vol, pan) for j in range(int((t1 - t0) / dt) + 1)]
street = lambda t0, d, v: (fx.add(fade(low(walla(d, 21 + int(t0)), 1500), .1, .2), t0, v, -.35), fx.add(fade(low(walla(d, 31 + int(t0)), 1100), .1, .2), t0, v * .8, .4), clop(t0 + .1, t0 + d - .1, 3.1, v * 1.7, 11, .45))
# 1. posting it
street(0.0, 1.62, .012); fx.add(slip(.98, 1.0, 5), 0.0, .040, 0); fx.add(silk(.2, 1.0, 21), .05, .014, .2); fx.add(paper(1.0, .24), 1.00, .026, 0); fx.add(land(1.0, 6), 1.40, .050, .05); fx.add(low(thud(1.0, 9, 90), 420), 1.40, .030, 0)
# 2. through the door
fx.add(hinge(.15), 1.63, .012, 0); fx.add(slip(.40, 1.0, 7), 1.62, .046, 0); fx.add(brassflap(1.0), 2.06, .060, 0); [fx.add(paper(1.0, .13), a, v, p) for a, v, p in ((2.16, .018, -.1), (2.34, .022, .1), (2.52, .018, -.08))]; fx.add(land(1.0, 8), 2.735, .095, 0); fx.add(low(thud(1.0, 4, 80), 360), 2.74, .050, 0)
# 3. picked up off the mat
shoe(3.02, 3.24, .2, .028, 30, .3); fx.add(silk(.24, 1.0, 22), 3.3, .018, 0); fx.add(paper(1.0, .22), 3.64, .036, 0); fx.add(shaped(whoosh(.6, 1.0), [(0, .1), (.35, 1), (.6, 0)]), 3.66, .022, 0); fx.add(paper(1.0, .2), 4.3, .012, .1)
# 4-5. Bath
street(4.74, 3.6, .017); fx.add(fade(tramr(1.9, 1.0), .15, .5), 4.7, .034, -.1); fx.add(tbell2(1.0), 5.02, .020, -.1); fx.add(tbell2(1.0), 5.26, .024, -.1); [fx.add(low(boot(1.0, 50 + j), 1700), 4.84 + .36 * j, .026, .35 * (-1) ** j) for j in range(5)]; fx.add(low(wheels(1.5, 1.0, 4), 800), 4.8, .020, .5)
fx.add(bigben(349.2, 2.6, 1.0), 5.72, .012, .2); fx.add(bigben(293.7, 2.6, 1.0), 6.42, .010, .2); fx.add(paper(1.0, .2), 6.40, .022, -.1); fx.add(silk(.2, 1.0, 24), 6.34, .018, -.1); fx.add(tbell2(1.0), 7.9, .006, -.6)
# 6. the mail train
fx.add(whistle(.62, 1.0), 8.40, .020, -.3); fx.add(whistle(.24, 1.0, (440, 554, 659, 830), 9), 10.62, .012, .3); fx.add(fade(rails(2.75, 1.0), .08, .12), 8.36, .040, 0); chuffs(8.4, 11.05, .165, .034, 0); fx.add(shaped(whoosh(.5, 1.0), [(0, .1), (.15, 1), (.5, 0)]), 8.3, .030, 0); fx.add(shaped(whoosh(1.2, 1.0), [(0, .1), (.7, 1), (1.2, 0)]), 9.8, .016, .2)
# 7. the sorting office
_hall = lambda t0, d, v, seed: (fx.add(fade(low(walla(d, seed), 1300), .1, .2), t0, v, .3), [fx.add(low(stampx(1.0), 1500), t0 + a * d, v * 1.7, p) for a, p in ((.12, -.6), (.37, .6), (.55, -.5), (.83, .7))], [fx.add(paper(1.0, .15), t0 + a * d, v * 1.1, p) for a, p in ((.05, .5), (.3, -.5), (.68, .4))])
_hall(11.12, 3.1, .013, 41); fx.add(silk(.2, 1.0, 25), 11.34, .014, -.1); fx.add(stampx(1.0), 11.86, .150, 0); fx.add(low(thud(1.0, 5, 100), 500), 11.86, .070, 0); fx.add(low(rattle(.2, 1.0, 5), 1800), 11.88, .012, .2)
# 8. a parcel, a nudge, a gap in the boards
fx.add(low(scrape(.52, 1.0, 9), 2400), 12.5, .060, 0); fx.add(low(tap(1.0), 900), 13.0, .030, .1); fx.add(slip(.16, 1.0, 9), 12.92, .034, .1); [fx.add(paper(1.0, .12), a, v, p) for a, v, p in ((13.1, .020, .2), (13.3, .022, 0), (13.5, .020, .15))]; fx.add(slip(.30, 1.0, 11, 700, 3600), 13.72, .050, .05); fx.add(low(land(1.0, 9), 700), 14.10, .046, 0)
# 9. a hundred and five years under the floor
tick(14.4, 18.3, .27, .012, .0); fx.add(fade(low(room(4.1, 8)[:int(4.1 * SR)], 300), .1, .2), 14.33, .020, 0)
for j, a in enumerate((14.74, 15.28, 15.82, 16.36, 16.9, 17.44)): fx.add(shaped(whoosh(.34, 1.0), [(0, .2), (.16, 1), (.34, 0)]), a, .032, .3 * (-1) ** j); fx.add(low(thud(1.0, 20 + j, 110), 520), a + .29, .026, 0); shoe(a + .33, a + .45, .11, .018, 60 + j, .2, 700)
fx.add(low(typer(14.95, 15.25, 5, .006, .4) or silk(.05), 900), 14.95, .0001, 0); fx.add(low(slam(1.0), 900), 17.78, .036, .2); fx.add(fade(low(wind(.9, 1.0, 9, 300), 600), .1, .3), 17.6, .016, 0)
# 10. Crystal Palace, 2021
fx.add(fade(traffic(2.9, 1.0), .05, .2), 18.44, .020, .3); fx.add(fade(low(passby(1.5, 1.0), 2200), .02, .2), 18.3, .030, .2); tw(18.6, 21.0, .007, 5, -.5); fx.add(shaped(whoosh(1.6, 1.0), [(0, .2), (.9, 1), (1.6, 0)]), 18.6, .020, 0); shoe(19.3, 21.1, .52, .014, 70, -.5); fx.add(fade(low(walla(1.9, 61), 1700), .2, .2), 19.3, .010, -.4); fx.add(silk(.25, 1.0, 26), 19.5, .012, .2)
# 11. in with the day's post
fx.add(fade(traffic(2.6, 1.0, 5), .05, .15), 21.3, .010, -.3); tw(21.4, 23.7, .006, 9, .5); fx.add(paper(1.0, .25), 21.36, .026, 0); fx.add(silk(.25, 1.0, 27), 21.95, .016, .2); fx.add(hinge(.18), 22.22, .013, 0); fx.add(slip(.78, 1.0, 13), 22.28, .060, 0); fx.add(brassflap(1.0, 8), 23.14, .085, 0); fx.add(low(land(1.0, 12), 1200), 23.52, .030, 0)
# 12. the stamp
fx.add(fade(low(room(4.4, 9)[:int(4.4 * SR)], 700), .1, .2), 23.96, .006, 0); fx.add(paper(1.0, .22), 24.0, .026, 0); fx.add(shaped(whoosh(1.0, 1.0), [(0, .1), (.6, 1), (1.0, 0)]), 24.5, .016, 0); fx.add(silk(.25, 1.0, 28), 25.66, .018, .3); fx.add(clink(1.0, 9), 26.24, .020, .2); fx.add(ding(.5, 2637, .7), 27.0, .006, .1)
# 13-14. two friends, 1916
fx.add(fade(fire(2.7, 1.0, 3), .1, .15), 28.43, .014, -.5); tick(28.6, 31.0, .5, .010, .5, (1050, 880)); fx.add(paper(1.0, .3), 29.1, .018, -.1); fx.add(silk(.2, 1.0, 29), 29.62, .010, 0); fx.add(clink(1.0, 4), 30.2, .006, .5)
fx.add(fade(fire(2.9, 1.0, 8), .1, .15), 31.1, .014, .5); [fx.add(scribble(.16 + .1 * hsh(j, 3), 1.0, 60 + j), a, .024, .1) for j, a in enumerate((31.2, 31.46, 31.74, 32.04, 32.36, 32.66))]; fx.add(achoo(1.0), 32.90, .050, -.1); fx.add(silk(.2, 1.0, 30), 33.3, .016, -.1); fx.add(low(wind(2.9, 1.0, 12, 380), 700), 31.1, .008, -.4)
# 15-16. one problem
fx.add(fade(traffic(1.9, 1.0, 7), .05, .15), 33.97, .010, .3); tw(34.0, 35.6, .006, 14, -.5); fx.add(paper(1.0, .2), 34.1, .016, -.1); fx.add(fade(fire(1.2, 1.0, 5), .05, .3), 35.88, .012, -.5); tick(35.92, 37.75, .30, .020, .35, (1050, 880)); [fx.add(shaped(whoosh(.5, 1.0), [(0, .1), (.25, 1), (.5, 0)]), a, .022, p) for a, p in ((36.38, -.2), (36.98, .2))]
# 17-18. the people at the address
fx.add(fade(low(room(4.4, 12)[:int(4.4 * SR)], 800), .1, .2), 37.8, .006, 0); tw(38.0, 41.8, .003, 21, .6); fx.add(paper(1.0, .22), 37.9, .022, 0); fx.add(low(creak(.25, 1.0, 190, 6), 1400), 38.7, .010, 0); fx.add(silk(.25, 1.0, 31), 39.38, .022, .3); fx.add(paper(1.0, .24), 40.14, .026, 0); fx.add(silk(.3, 1.0, 32), 40.55, .016, -.2); fx.add(paper(1.0, .18), 41.3, .016, 0)
# 19. nobody can say
fx.add(fade(low(walla(2.9, 71), 1400), .1, .2), 42.24, .012, .3); fx.add(fade(low(wheels(2.8, 1.0, 9), 700), .1, .2), 42.26, .012, -.6); [fx.add(paper(1.0, .15), a, .011, p) for a, p in ((42.5, -.6), (43.0, .6), (43.9, -.5), (44.6, .6))]; fx.add(paper(1.0, .22), 42.34, .020, -.1); [fx.add(silk(.25, 1.0, 33 + j), a, .022, p) for j, (a, p) in enumerate(((43.3, 0), (43.55, -.3), (43.8, .3)))]
# 20. written then, read now
fx.add(fade(fire(1.6, 1.0, 11), .1, .1), 45.16, .010, .5); [fx.add(scribble(.13 + .07 * hsh(j, 3), 1.0, 90 + j), 45.2 + .165 * j, .036 * (.8 + .4 * hsh(j, 7)), -.1 + .03 * j) for j in range(8)]; fx.add(shaped(whoosh(.5, 1.0), [(0, .1), (.28, 1), (.5, 0)]), 46.5, .026, 0); fx.add(paper(1.0, .2), 46.9, .020, 0)
# 21. over London
fx.add(fade(wind(2.3, 1.0, 14, 420), .1, .3), 47.5, .020, 0); fx.add(fade(low(traffic(2.3, 1.0, 9), 900), .1, .3), 47.5, .014, .3); tw(47.6, 49.5, .007, 31, .5); fx.add(paper(1.0, .2), 47.7, .014, 0); fx.add(silk(.2, 1.0, 40), 48.55, .012, 0)
# 22-23. too late ... and round again
fx.add(fade(traffic(3.8, 1.0, 11), .1, .3), 49.7, .012, -.3); tw(49.8, 52.6, .006, 41, -.5); tick(49.8, 51.8, .25, .016, .2, (2600, 2200)); shoe(50.0, 51.7, .55, .010, 80, .5); fx.add(slip(.98, 1.0, 15), 51.95, .048, 0); fx.add(paper(1.0, .22), 52.96, .024, 0); fx.add(land(1.0, 14), 53.28, .070, .05); fx.add(low(thud(1.0, 9, 90), 420), 53.28, .040, 0)
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.0), (53.4, 1.0), (53.6, 0.3)]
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

def phorn(f, d, v=.2):   # a small brass post horn: bright, a little thin, with a breath of a start
    n = int((d + .10) * SR); t = tt(n); fr = f * (1 - .03 * np.exp(-t / .018)) * (1 + .004 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - .2) / .3, 0, 1)); ph = 2 * np.pi * np.cumsum(fr) / SR; b = .5 + .5 * np.exp(-t / .12)
    x = sum(np.sin(k * ph) * a * b ** (k * .22) for k, a in ((1, 1), (2, .72), (3, .5), (4, .3), (5, .18), (6, .10))); return v * norm(x) * seg(n, .016, .11)
ph = lambda seq, t0, bt, v=.2, pan=-.15: [put(phorn(hz(a), d * bt, v), t0 + b * bt, 1.0, pan) for a, b, d in seq]
pno = lambda seq, t0, bt, v=.3, pan=.05, dur=2.0: [put(piano(hz(a), dur, v), t0 + b * bt, 1.0, pan) for a, b, *d in seq]
cele = lambda seq, t0, bt, v=.2, pan=.12: [put(celesta(hz(a), max(.8, d * bt * 1.8), v), t0 + b * bt, 1.0, pan) for a, b, d in seq]
vb = lambda seq, t0, bt, v=.16, pan=.2: [put(vibe(hz(a), 1.5, v), t0 + b * bt, 1.0, pan) for a, b, *d in seq]
def snr(vel=1.0, seed=1, d=.16): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(.8 * filt(r.standard_normal(n), 900, 8500) * np.exp(-t * 26) + .7 * np.sin(2 * np.pi * np.cumsum(205 * (1 + .4 * np.exp(-t * 60))) / SR) * np.exp(-t * 24))
def comp(t0, n, bt, chs, v=.22, fn=piano):   # a parlour piano's left hand: bass note, then the chord
    for k in range(n):
        c = chs[k * len(chs) // n]; put(fn(hz(c[0]), 1.0, v * 1.15) if k % 2 == 0 else np.zeros(8), t0 + bt * k, 1.0, -.1)
        if k % 2: [put(fn(hz(x), .8, v * .55), t0 + bt * k, 1.0, -.05 + .05 * i) for i, x in enumerate(c[1:])]
CALL = [('C5', 0, .42), ('F5', .5, .42), ('A5', 1, .85), ('F5', 2, .42), ('C5', 2.5, .42), ('F5', 3, 1.0)]       # the call: only notes a plain horn can play
ANS = [('A5', 0, .42), ('G5', .5, .42), ('F5', 1, .42), ('D5', 1.5, .42), ('C5', 2, .42), ('E5', 2.5, .42), ('F5', 3, 1.0)]
dn = lambda seq: tr(seq, -1)
Fm_, Dm_, Gm_, C7_, Bb_ = ('F2', 'A3', 'C4', 'F4'), ('D2', 'A3', 'D4', 'F4'), ('G2', 'A#3', 'D4', 'G4'), ('C2', 'A#3', 'E4', 'G4'), ('A#1', 'A#3', 'D4', 'F4')
# 1. the letter sets off
q = 1.62 / 4; put(timp(hz('F2'), .6), 0); put(cymbal(.16, 1.2), 0, 1.0, .2); ph(dn(CALL), 0.0, q, .26); comp(0.0, 4, q, [Fm_, C7_], .24); [put(pizz(hz(x), vel=.20), q * j, 1.0, .25) for j, x in enumerate(['F3', 'C4', 'A3', 'C4'])]
# 2. ... and falls out of a door a century later
[put(harp(hz(x), 1.4, .17), 1.66 + .095 * j, 1.0, .5 - .1 * j) for j, x in enumerate(['C6', 'A#5', 'G5', 'F5', 'D5', 'C5', 'A#4', 'G4', 'E4', 'C4', 'A#3'])]; put(pad(['C3', 'G3', 'A#3', 'E4'], 1.1, .8, .2, .2), 1.62, .22); put(timp(hz('F2'), .9), 2.74); put(ub(hz('F2'), 1.0, .42), 2.74); st(['F2', 'C3', 'A3'], 2.74, .6, .24, .012, .4, 1500)
# 3. how is that possible?
put(pad(['D3', 'A3', 'E4', 'G4'], 1.7, .8, .3, .3), 3.04, .26); cele([('A5', 0, .5), ('E5', .5, .5), ('G5', 1, .5), ('D5', 1.5, .5), ('E5', 2, 1.2)], 3.1, .33, .24); vb([('D4', 0), ('A4', 1), ('E5', 2)], 3.1, .33, .14); put(rev_cymbal(.8, .22), 3.98)
# 4-5. Bath, 1916: a parlour piano, a tuba, a horn
q = 3.6 / 8; put(cymbal(.20, 1.4), 4.74, 1.0, .2); put(timp(hz('F2'), .6), 4.74); comp(4.74, 8, q, [Fm_, Dm_, Gm_, C7_], .26); pno(CALL, 4.74, q, .30); pno(ANS, 4.74 + 4 * q, q, .28); [put(tuba(hz(x), q * .8, .26), 4.74 + q * j, 1.0, -.2) for j, x in enumerate(['F2', 'C2', 'D2', 'A1', 'G1', 'D2', 'C2', 'E2'])]; ph(dn([('C5', 0, .4), ('F5', .5, .4), ('A5', 1, .9)]), 4.74, q, .16); [put(brush(.07), 4.74 + q * (j + .5), 1.0, .2) for j in range(8)]
# 6. the mail train
q = 2.78 / 8; [put(snr(.05 if j % 2 else .09, 30 + j, .09), 8.34 + q / 2 * j, 1.0, .15) for j in range(16)]; [put(ub(hz(x), q * .7, .38), 8.34 + q * j) for j, x in enumerate(['F2', 'C2', 'F2', 'A2', 'A#2', 'D2', 'C2', 'E2'])]; ost(8.34, 11.10, ['F2', 'F2', 'A#2', 'C3'], q / 2, .15, .5); fd(([('C5', 0, .9), ('F5', 1, .9), ('A5', 2, .9), ('C6', 3, .9), ('D6', 4, .45), ('C6', 4.5, .45), ('A#5', 5, .45), ('A5', 5.5, .45), ('G5', 6, .9), ('E5', 7, .8)]), 8.34, .17, q); ph(dn(CALL), 8.34, q, .22)
# 7. but somehow ...
q = 1.48 / 4; creep(11.12, 4, q, ['D2', 'D2', 'C#2', 'C#2'], .30); tune(bassoon, [('D3', 0, .4), ('F3', .5, .4), ('A3', 1, .8), ('G#3', 2, .4), ('G3', 2.5, .4), ('E3', 3, .8)], 11.12, .30, q, .2); put(timp(hz('D2'), .5), 11.86)
# 8. ... it slips away
[put(celesta(hz(x), 1.2, .20), 12.98 + .10 * j, 1.0, .3 - .06 * j) for j, x in enumerate(['A5', 'G#5', 'F5', 'D5', 'C#5', 'A4', 'G#4'])]; put(tremolo(['D3', 'G#3', 'B3'], 1.3, .17, 10, 1400, .3, .2), 12.62); put(pizz(hz('A3'), vel=.28), 12.62); put(pizz(hz('C#4'), vel=.24), 12.9); put(timp(hz('D2'), .9, 2.2), 14.12); put(boom(1.6, 1.0), 14.12, .22)
# 9. the years go by overhead: each decade gets one bar of the call in its own sound
put(pad(['D2', 'A2', 'D3'], 4.0, .9, .4, .5), 14.33, .26); S9 = [14.38, 15.00, 15.56, 16.10, 16.64, 17.18]
pno([('D4', 0), ('F4', .13), ('A4', .26)], S9[0], 1.0, .30); [put(bjo(hz(x), .3, .26), S9[1] + .1 * j, 1.0, .2) for j, x in enumerate(['A4', 'D5', 'F5', 'A5'])]; [put(mt(hz(x), .11, .30), S9[2] + .12 * j, 1.0, -.1) for j, x in enumerate(['G4', 'A#4', 'D5', 'G5'])]; [put(snr(.07, 70 + j, .09), S9[2] + .12 * j, 1.0, .2) for j in range(4)]
vb([('A4', 0), ('C#5', .1), ('E5', .2), ('G5', .3)], S9[3], 1.0, .26); [put(organ([x], .11, .20, .06), S9[4] + .13 * j, 1.0, .1) for j, x in enumerate(['D5', 'F5', 'A5', 'F5'])]; [put(syn(hz(x), .12, .26, 2400), S9[5] + .065 * j, 1.0, .2 * (-1) ** j) for j, x in enumerate(['A#3', 'D4', 'F4', 'A#4', 'D5', 'F5', 'A#5'])]; put(kick(.34), S9[5]); put(snap(.16), S9[5] + .26)
[put(ub(hz(x), .5, .34), a) for a, x in zip([14.34] + S9[1:], ('D2', 'D2', 'G2', 'A2', 'D2', 'A#1'))]; pno([('C5', 0), ('F5', .2)], 17.86, 1.0, .20, .1); put(pad(['A#2', 'F3', 'C4'], .9, .8, .2, .2), 17.74, .24)
# 10. 2021: the same call, on a soft synthesizer
q = 2.86 / 6; put(rev_cymbal(.6, .24), 17.84); pulse(18.44, 21.28, ['F2', 'F2', 'A#1', 'C2'], .24, 800, dr=.75, hats=.04); put(pad(['F2', 'C3', 'A3', 'E4'], 1.4, .8, .1, .2), 18.44, .30); put(pad(['A#1', 'F3', 'A3', 'D4'], 1.4, .8, .1, .2), 19.87, .30); vb(CALL, 18.44, q, .24); cele([('A5', 4, .5), ('C6', 4.5, .5), ('G5', 5, .9)], 18.44, q, .20)
# 11. in it goes
pulse(21.3, 23.0, ['D2', 'D2', 'G2', 'C2'], .22, 700, dr=.5, hats=.035); put(pad(['D2', 'A2', 'F3', 'C4'], 1.7, .8, .1, .2), 21.3, .28); cele([('D5', 0, .5), ('A5', .5, .5), ('F5', 1, .5), ('C6', 1.5, .5), ('D5', 2, .5), ('A5', 2.5, .5), ('G5', 3, .9)], 21.34, .42, .18); put(riser(.9, .25, 200, 2400), 22.24, .10); put(timp(hz('F2'), .8), 23.15); ph(dn([('C5', 0, .18), ('F5', .2, .18), ('A5', .4, .45)]), 23.22, 1.0, .22); put(ub(hz('F2'), .8, .38), 23.15)
# 12. look closer: a king, not a queen
q = 2.5 / 6; [put(pizz(hz(x), vel=.24 if j % 2 == 0 else .15), 23.96 + q / 2 * j, 1.0, .1) for j, x in enumerate(['D3', 'A3', 'F3', 'A3', 'D3', 'A3', 'C3', 'G3', 'E3', 'G3', 'C3', 'G3'])]; tune(clar, [('D4', 0, .45), ('F4', .5, .45), ('A4', 1, .9), ('C5', 2, .45), ('A4', 2.5, .45), ('G4', 3, 1.4), ('E4', 5, .8)], 23.96, .24, q, -.15)
br([('C4', 0, .18), ('C4', .2, .09), ('C4', .3, .09), ('F4', .4, .34), ('A4', .8, .34), ('C5', 1.2, .6)], 26.48, 1.0, .30, -.1, 2600); st(['F2', 'C3', 'A3'], 26.88, .8, .24, .05, .2, 1900); st(['A#1', 'D3', 'A#3', 'F4'], 27.68, .72, .24, .05, .2, 1900); put(timp(hz('F2'), .7), 26.88); put(timp(hz('A#1'), .7), 27.68); put(glock(hz('F6'), .9, .12), 27.34, 1.0, .3)
# 13. Katie: a slow parlour waltz
q = 2.67 / 6; [put(piano(hz(x), 1.2, v), 28.43 + q * j, 1.0, -.1) for j, (x, v) in enumerate((('F2', .26), ('A3', .14), ('C4', .14), ('D2', .26), ('A3', .14), ('D4', .14)))]; [put(piano(hz(x), 1.0, .12), 28.43 + q * j, 1.0, 0) for j, x in ((1, 'F4'), (2, 'F4'), (4, 'F4'), (5, 'F4'))]; fd([('C5', 0, .95), ('F5', 1, .95), ('A5', 2, .95), ('G5', 3, .95), ('F5', 4, .95), ('D5', 5, .95)], 28.43, .18, q, .2); pno([('C4', 0), ('F4', 1), ('A4', 2), ('G4', 3), ('F4', 4), ('D4', 5)], 28.43, q, .20)
# 14. Christabel: the same waltz, with a cold
q = 2.87 / 6; [put(piano(hz(x), 1.2, v), 31.1 + q * j, 1.0, -.1) for j, (x, v) in enumerate((('G2', .26), ('A#3', .14), ('D4', .14), ('C2', .26), ('A#3', .14)))]; [put(piano(hz(x), 1.0, .12), 31.1 + q * j, 1.0, 0) for j, x in ((1, 'G4'), (2, 'G4'), (4, 'E4'))]; tune(bassoon, [('G3', 0, .95), ('A#3', 1, .95), ('D4', 2, .95), ('C4', 3, .7)], 31.1, .32, q, -.15); put(pizz(hz('C4'), vel=.26), 33.30); put(pizz(hz('G3'), vel=.24), 33.62)
# 15. one problem
[put(pizz(hz(x), vel=v), a, 1.0, -.1) for x, a, v in (('A#2', 33.97, .36), ('A2', 34.42, .36), ('G#2', 34.84, .40))]; put(tremolo(['G#2', 'D3', 'F3'], .9, .17, 9, 1200, .08, .25), 34.84); put(timp(hz('G#1'), .6), 34.84); pno([('D5', 0), ('G#4', .3)], 35.1, 1.0, .18)
# 16. gone: the tune loses a note each time
pno([('C5', 0), ('F5', .2), ('A5', .4)], 35.90, 1.0, .26); pno([('C5', 0), ('F5', .2)], 36.52, 1.0, .20); pno([('C5', 0)], 37.12, 1.0, .18); put(pad(['D2', 'A2', 'F3'], 1.9, .8, .3, .4), 35.88, .24)
# 17-18. two people and no idea
q = 2.3 / 5; creep(37.8, 5, q, ['F2', 'D2', 'G2', 'C2', 'C2'], .28); vb([('A4', 0), ('C5', .5), ('F5', 1), ('E5', 2), ('D5', 2.5), ('B4', 3)], 37.8, q, .18); tune(clar, [('G4', 3.4, .3), ('B4', 3.8, .9)], 37.8, .20, q, -.2)
q = 2.14 / 5; creep(40.1, 5, q, ['D2', 'G2', 'C2', 'A1', 'C#2'], .28); vb([('F5', 0), ('E5', .5), ('C5', 1), ('D5', 2), ('F5', 2.5), ('G#5', 3)], 40.1, q, .18); tune(bassoon, [('D3', .5, .4), ('F3', 1, .4), ('G#3', 1.5, .9), ('G3', 3, .4), ('G#3', 3.5, .9)], 40.1, .28, q, .2)
# 19. a small official march that runs out of answers
q = 2.92 / 7; [put(tuba(hz(x), q * .7, .32), 42.24 + q * j, 1.0, -.2) for j, x in enumerate(['F2', 'C2', 'F2', 'C2'])]; [put(snr(.06, 80 + j, .10), 42.24 + q * (j + .5), 1.0, .2) for j in range(4)]; tune(clar, [('F4', 0, .4), ('A4', .5, .4), ('C5', 1, .4), ('A4', 1.5, .4), ('D5', 2, .4), ('C5', 2.5, .4), ('B4', 3, .8)], 42.24, .26, q, 0); wah('D4', 'C#4', 43.96, .34, .30); wah('B3', 'G#3', 44.38, .60, .30); put(pizz(hz('C2'), vel=.34), 44.9)
# 20. My dear Katie: the call, slowly, on the old piano ... and then on everything
q = .39; pno(dn(CALL)[:6], 45.18, q, .26, 0, 2.6); pno([('F2', 0), ('C3', .5), ('D3', 2), ('A#2', 3)], 45.18, q, .16, -.15, 2.4); put(pad(['A#2', 'F3', 'A3', 'D4'], 1.2, .9, .3, .2), 46.5, .30); hrp(['C4', 'E4', 'G4', 'A#4', 'C5', 'E5', 'G5', 'A#5', 'C6'], 46.90, .065, .16); put(rev_cymbal(.9, .30), 46.62); put(riser(.8, .2, 200, 2600), 46.7, .10)
# 21. 1916 and 2021 together
q = 2.2 / 5; put(timp(hz('F2'), .9), 47.5); put(cymbal(.34, 2.0), 47.5, 1.0, .2); ph(dn(CALL), 47.5, q, .26); pno(CALL, 47.5, q, .28); fd([('A5', 0, 1.9), ('C6', 2, .95), ('A5', 3, .95), ('G5', 4, .9)], 47.5, .17, q); st(['F2', 'C3', 'A3', 'F4'], 47.5, 1.25, .30, .05, .2, 2300); st(['A#1', 'D3', 'A#3', 'F4'], 48.82, .85, .30, .05, .15, 2300); pulse(47.5, 49.66, ['F2', 'F2', 'A#1', 'C2'], .17, 800, dr=.6, hats=.035); hrp(['F4', 'A4', 'C5', 'F5', 'A5', 'C6'], 47.5, .06, .14)
# 22. a hundred and seven years too late
q = 2.2 / 5; put(timp(hz('D2'), .6), 49.7); st(['D2', 'A2', 'F3', 'D4'], 49.7, .85, .26, .05, .2, 2000); st(['G2', 'D3', 'A#3', 'F4'], 50.58, .62, .26, .05, .15, 2000); st(['C2', 'G2', 'A#3', 'E4'], 51.24, .62, .26, .05, .15, 2000); pno([('A4', 0), ('D5', .5), ('F5', 1), ('D5', 2), ('A#4', 2.5), ('G4', 3), ('E5', 3.5), ('G5', 4)], 49.7, q, .24); cele([('F5', 1, .9), ('D5', 2, .9), ('E5', 3.5, .9)], 49.7, q, .15); [put(ub(hz(x), .5, .34), a) for x, a in (('D2', 49.7), ('G2', 50.58), ('C2', 51.24))]
# 23. and into the box again
q = 1.62 / 4; put(timp(hz('F2'), .7), 51.9); ph(dn(CALL)[:5], 51.9, q, .22); comp(51.9, 4, q, [Fm_, C7_], .20); st(['F2', 'C3', 'A3'], 51.9, .7, .22, .05, .2, 1800); st(['C2', 'G2', 'A#3', 'E4'], 52.7, .5, .22, .05, .1, 1800); put(timp(hz('F2'), .9, .4), 53.28); put(pizz(hz('F2'), vel=.40), 53.28)
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.0), (53.6, 1.0)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
OUT = [(-0.3, 1.62, 1), (4.74, 11.1, 1), (18.44, 23.96, 1), (33.97, 35.88, 1), (47.5, 54, 1)]; bed(air(70, 650), OUT, 0.0055, -0.35); bed(air(90, 1400), OUT, 0.0040, 0.35)   # open air
INS = [(1.6, 4.74, 1), (11.1, 18.44, 1), (23.96, 33.97, 1), (35.88, 47.5, 1)]; bed(air(60, 420), INS, 0.0050, 0.1); bed(room(DUR, 34)[:N], INS, 0.0040, -0.2)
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


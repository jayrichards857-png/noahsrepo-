# ================= CASTLE BRAVO, 1954: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, in C minor, for strings, horns, harp, piano, celesta and low drums. One slow tune runs through it. It is only a
# few notes at sea before dawn, stops dead when the light comes (light arrives first and in silence; the sound is late), is swallowed
# by the full orchestra at the blast, and is then heard plainly for the first time as a lament on one piano when the ash falls on
# Rongelap. It turns to a march in Tokyo, and closes at the memorial in C major, unresolved until the last bell.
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
def pbell(f, d=4.5, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * m * t + k) * np.exp(-t * q) for k, (m, a, q) in enumerate([(0.5, .55, .6), (1, 1, .8), (1.189, .6, 1.2), (1.5, .35, 1.6), (2, .7, 1.7), (2.52, .25, 2.6), (3.01, .25, 3.2), (4.1, .18, 5)]))) * np.minimum(1, t / 0.003)
def hammer(vel=1.0, seed=1): r = np.random.default_rng(seed); n = int(0.22 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 310 * r.uniform(.94, 1.06) * t) * np.exp(-t * 38) + 0.7 * np.sin(2 * np.pi * 165 * t) * np.exp(-t * 30) + 0.8 * filt(r.standard_normal(n), 900, 6000) * np.exp(-t * 130) + 0.25 * np.sin(2 * np.pi * 2350 * t) * np.exp(-t * 45))
def motor(d, rate=30, vel=1.0, seed=5, lo=70, hi=1500, rough=0.10):   # four cylinders, no silencer: a train of soft bangs, never quite even
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n + 6000); at = 0.0; j = 0
    b = [norm(filt(r.standard_normal(2600), lo, hi) * np.exp(-tt(2600) * 95)) + 0.9 * np.sin(2 * np.pi * (74 + 5 * k) * tt(2600)) * np.exp(-tt(2600) * 60) for k in range(4)]
    f = rate if callable(rate) else (lambda a: rate)
    while at < d: i = int(at * SR); x[i:i + 2600] += b[j % 4] * (1, .82, .93, .78)[j % 4] * r.uniform(.8, 1.1); at += (1 + r.normal(0, rough * .4)) / f(at); j += 1
    return vel * norm(np.tanh(1.3 * x[:n]))
def steamhorn(d=1.6, vel=1.0, f=116): n = int(d * SR); t = tt(n); return vel * norm(sum(np.sin(2 * np.pi * f * h * t * (1 + .0008 * np.sin(5 * t))) / h ** .8 for h in (1, 1.5, 2, 3, 4, 5)) + .15 * filt(np.random.default_rng(6).standard_normal(n), 150, 1200)) * np.minimum(1, t / .14) * np.clip((d - t) / .35, 0, 1)
def canvas(d, vel=1.0, seed=4): r = np.random.default_rng(seed); n = int(d * SR); return vel * norm(filt(r.standard_normal(n), 220, 2800) * np.clip(filt(r.standard_normal(n), 5, 16) * 9, 0, 2.4))   # muslin rippling
def sand(vel=1.0, seed=1): r = np.random.default_rng(seed); n = int(0.2 * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 700, 5200)) * np.minimum(1, t / .03) * np.exp(-t * 19)
def sandrun(t0, t1, dt, vol, pan=0.0, seed=0): [fx.add(sand(1.0, seed + j), t0 + j * dt, vol * (.75 + .5 * hsh(j, seed)), pan + .1 * (-1) ** j) for j in range(int((t1 - t0) / dt))]
def steps1(ts, vol, pan=0.0, seed=0): [fx.add(boot(1.0, 340 + seed + j % 9), a, vol * (.8 + .4 * hsh(j, seed)), pan) for j, a in enumerate(ts)]
def field(vel=1.0, seed=1):   # the deep side drum of a marching company
    r = np.random.default_rng(seed); n = int(0.45 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(98 * (1 + 0.6 * np.exp(-t * 40))) / SR) * np.exp(-t * 11) + 0.5 * filt(r.standard_normal(n), 500, 4200) * np.exp(-t * 26)) * np.minimum(1, t / 0.0015)
B = 0.6
W0 = lambda d, seed=21, f=520: fade(wind(d, 1.0, seed, f), 0.12, 0.15)
def geiger(d, rate, vel=1.0, seed=3):   # single clicks at random, more of them as the probe comes close
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n + 600); at = 0.0
    while True:
        at += r.exponential(1 / max(.5, rate(at)))
        if at >= d: break
        i = int(at * SR); m = 260; x[i:i + m] += r.uniform(.6, 1) * norm(filt(r.standard_normal(m), 1400, 5200)) * np.exp(-tt(m) * 900)
    return vel * norm(x[:n])
def blast(d, vel=1.0, seed=11):   # the shock wave: a hard front, then a long rolling fall
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); g = np.clip(0.8 + 5 * filt(r.standard_normal(n), 1.5, 7), 0.3, 2.2)
    return vel * norm(1.3 * np.sin(2 * np.pi * np.cumsum(30 + 46 * np.exp(-t * 5)) / SR) * np.exp(-t * 1.5) + filt(r.standard_normal(n), 30, 240) * g * np.exp(-t * .85) + .6 * filt(r.standard_normal(n), 240, 2600) * np.exp(-t * 3.4)) * np.minimum(1, t / .006)
def sbell(d, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm((np.sin(2 * np.pi * 1720 * t) + .6 * np.sin(2 * np.pi * 2590 * t) + .4 * np.sin(2 * np.pi * 4130 * t)) * (.35 + .65 * np.exp(-((t * 17) % 1) * 4))) * np.minimum(1, t / .005) * np.clip((d - t) / .25, 0, 1)   # an electric school bell
def static(d, vel=1.0, seed=5): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 700, 3000) * np.clip(.6 + 4 * filt(r.standard_normal(n), 2, 8), .2, 2) + .35 * np.sin(2 * np.pi * (900 + 240 * np.sin(2 * np.pi * .7 * t)) * t))
def flakes(d, vel=1.0, seed=9): r = np.random.default_rng(seed); n = int(d * SR); x = .25 * filt(r.standard_normal(n), 3000, 9000); m = 300; [x.__setitem__(slice(i, i + m), x[i:i + m] + r.uniform(.3, 1) * filt(r.standard_normal(m), 2500, 9000) * np.exp(-tt(m) * 900)) for i in r.integers(0, n - m, int(46 * d))]; return vel * norm(x)   # dry ash ticking down on leaves and planks
low = lambda x, f=420: norm(filt(x, 30, f))
# 1. before dawn, a wooden boat; then the light, with no sound at all
fx.add(fade(waves(2.7, 1.0, 1.5, 8, 2400), 0.02, 0.2), 0.0, 0.085); fx.add(creak(0.5, 1.0, 150, 30), 0.35, 0.026, -0.3); fx.add(creak(0.45, 1.0, 190, 31), 1.95, 0.024, 0.3); fx.add(shaped(motor(2.6, 7, 1.0, 5, 50, 420), [(0, .7), (1.2, .7), (1.5, .35), (2.6, .35)]), 0.0, 0.030, -0.4); fx.add(shaped(whoosh(0.9, 1.0), [(0, .2), (.35, 1), (.9, 0)]), 1.06, 0.040); fx.add(shaped(hiss(1.1, 1.0), [(0, 1), (1.1, 0)]), 1.33, 0.012)
# 2. the ship: a held breath, and then the shock wave gets there
fx.add(W0(3.7, 21, 460), 2.5, 0.030, -0.2); fx.add(fade(low(waves(3.6, 1.0, 2.2, 9, 900), 900), 0.2, 0.2), 2.55, 0.030); [fx.add(tap(1.0), a, 0.022, p) for a, p in ((2.86, -.4), (3.02, .3))]; fx.add(blast(2.6, 1.0, 11), 5.10, 0.095); fx.add(shaped(wind(1.3, 1.0, 24, 700), [(0, 0), (.15, 1), (1.3, .1)]), 5.1, 0.070); [fx.add(paper(1.0, 0.35), 5.16 + 0.12 * j, 0.024, -0.5 + 0.2 * j) for j in range(6)]; fx.add(rattle(0.8, 1.0, 4), 5.12, 0.016, 0.5)
# 3. the chart room: a radio, a clock, a stamped folder
fx.add(fade(static(1.9), 0.1, 0.2), 6.25, 0.007, -0.6); [fx.add(beep(820, 0.05 if j % 3 else 0.12, 1.0), 6.3 + 0.17 * j, 0.0045, -0.6) for j in range(9)]; [fx.add(tap(1.0) if j % 2 else click(1.0, 0.014, 900, 5200), 6.25 + 0.5 * j, 0.013, 0.4) for j in range(7)]; fx.add(paper(1.0, 0.3), 6.62, 0.046, 0.2); fx.add(silk(0.3, 1.0, 61), 6.6, 0.020)
# 4. a pin in the chart; the real place from the air
fx.add(silk(0.35, 1.0, 62), 8.55, 0.020, 0.3); fx.add(thud(1.0, 23, 210), 9.24, 0.072, 0.0); fx.add(tap(1.0), 9.24, 0.034); fx.add(shaped(whoosh(1.0, 1.0), [(0, .1), (.5, 1), (1, 0)]), 9.5, 0.040); fx.add(W0(1.5, 25, 420), 9.75, 0.040); fx.add(fade(waves(1.5, 1.0, 1.6, 10, 1700), 0.2, 0.2), 9.75, 0.024, 0.3); fx.add(tap(1.0), 10.4, 0.030, -0.3)
# 5. the test island at work
fx.add(shaped(motor(2.6, 23, 1.0, 6, 60, 700, .05), [(0, .35), (2.6, 1)]), 11.2, 0.038, 0.35); fx.add(fade(wheels(2.6, 1.0, 84), 0.15, 0.2), 11.2, 0.012, 0.35); [fx.add(hammer(1.0, 50 + j), a, 0.013, -0.5) for j, a in enumerate((11.5, 11.86, 12.22, 13.0, 13.36))]; fx.add(fade(murmur(2.6, 1.0, 5, 7), 0.15, 0.2), 11.2, 0.013, -0.2); fx.add(gull(1.0, 0.4), 12.0, 0.010, 0.6); fx.add(fade(waves(2.6, 1.0, 1.9, 11, 1700), 0.2, 0.2), 11.2, 0.016, -0.5)
# 6. duck and cover
fx.add(sbell(0.85), 13.80, 0.020, 0.3); [fx.add(shaped(scrape(0.2, 1.0, 14 + j), [(0, 0), (.08, 1), (.2, 0)]), 13.84 + 0.11 * j, 0.016, 0.5 * (-1) ** j) for j in range(5)]; steps1([13.9, 14.02, 14.1, 14.24], 0.016, -0.2, 7); fx.add(silk(0.4, 1.0, 64), 13.95, 0.026); fx.add(shaped(creak(0.7, 1.0, 420, 32), [(0, 0), (.4, 1), (.7, 0)]), 14.1, 0.012, -0.6)
# 7. the blast: a white hush, then all of it
fx.add(shaped(hiss(0.5, 1.0), [(0, 1), (.5, .2)]), 15.45, 0.020); fx.add(blast(3.2, 1.0, 12), 15.62, 0.140); fx.add(shaped(rumble(3.0, 1.0, 13, 150), [(0, 0), (.25, 1), (1.6, .7), (3.0, .2)]), 15.6, 0.080); fx.add(shaped(wind(2.7, 1.0, 26, 560), [(0, 0), (.4, 1), (2.7, .3)]), 15.75, 0.046, 0.2); fx.add(shaped(crackle(2.4, 1.0, 40, 36), [(0, 1), (2.4, .1)]), 15.8, 0.012, -0.3)
# 8-9. the wind carries it; it sinks through the water
fx.add(shaped(wind(2.6, 1.0, 27, 380), [(0, .3), (1.2, 1), (2.6, .5)]), 18.4, 0.056); fx.add(fade(flakes(2.0), 0.6, 0.3), 18.9, 0.008); fx.add(fade(low(waves(1.8, 1.0, 1.3, 12, 500), 340), 0.05, 0.12), 20.82, 0.044); fx.add(bubbles(1.6, 1.0, 11), 20.9, 0.022, 0.3); fx.add(shaped(low(whoosh(0.7, 1.0), 700), [(0, .5), (.2, 1), (.7, 0)]), 20.8, 0.032)
# 10-11. Rongelap: small sounds
fx.add(fade(waves(3.0, 1.0, 2.4, 13, 1900), 0.2, 0.2), 22.45, 0.026, 0.3); fx.add(fade(flakes(3.0, 1.0, 10), 0.2, 0.2), 22.45, 0.013); fx.add(W0(3.0, 28, 360), 22.45, 0.020, -0.4); fx.add(silk(0.3, 1.0, 66), 24.02, 0.020); [fx.add(rustle(0.16, 1.0, 60, 2500, 9000, 70 + j), 24.2 + 0.31 * j, 0.012, 0.15 * (-1) ** j) for j in range(4)]
# 12. leaving
fx.add(fade(waves(1.9, 1.0, 1.4, 14, 2300), 0.15, 0.2), 25.35, 0.046, -0.2); fx.add(fade(motor(1.9, 12, 1.0, 9, 50, 460, .06), 0.2, 0.2), 25.4, 0.026, -0.5); sandrun(25.45, 27.2, 0.23, 0.024, 0.2, 3); sandrun(25.52, 27.2, 0.31, 0.020, -0.3, 23); fx.add(gull(1.0, 0.4), 25.9, 0.009, 0.6); fx.add(creak(0.4, 1.0, 190, 35), 26.4, 0.018, -0.4)
# 13. the Lucky Dragon, hauling
fx.add(fade(waves(2.4, 1.0, 1.4, 15, 2600), 0.1, 0.2), 27.22, 0.060); fx.add(fade(motor(2.35, 8, 1.0, 10, 50, 440), 0.1, 0.2), 27.22, 0.030, -0.3); [fx.add(creak(0.36, 1.0, 170 + 25 * j, 37 + j), 27.4 + 0.6 * j, 0.022, 0.35) for j in range(4)]; fx.add(fade(flakes(2.3, 1.0, 12), 0.2, 0.2), 27.25, 0.012); fx.add(gull(1.0, 0.4), 28.5, 0.010, -0.5)
# 14. Yaizu harbour
fx.add(fade(waves(2.4, 1.0, 2.1, 16, 1500), 0.15, 0.2), 29.5, 0.028, -0.4); fx.add(steamhorn(1.1, 1.0, 146), 29.62, 0.012, -0.5); [fx.add(gull(1.0, 0.42), a, 0.012, p) for a, p in ((30.1, .5), (31.2, -.3))]; steps1([29.75 + 0.42 * j for j in range(5)], 0.024, 0.3, 11); fx.add(fade(murmur(2.3, 1.0, 88, 8), 0.2, 0.2), 29.55, 0.015, 0.3); fx.add(creak(0.4, 1.0, 140, 42), 30.6, 0.016, -0.5)
# 15. the street
fx.add(shaped(crowd(2.0, 1.0, 21), [(0, .3), (.8, 1), (2.0, .7)]), 31.82, 0.026, 0.1); [steps1([31.9 + 0.31 * j + 0.05 * q for j in range(6)], 0.018, 0.5 * (-1) ** q, 20 + q) for q in range(3)]; fx.add(fade(canvas(1.8, 1.0, 7), 0.1, 0.2), 31.9, 0.012, -0.3)
# 16. the needle climbs
fx.add(geiger(1.55, lambda a: 5 + 60 * min(1, a / .8) ** 2, 1.0, 4), 33.78, 0.075, 0.1); fx.add(fade(murmur(1.6, 1.0, 97, 8), 0.1, 0.15), 33.75, 0.014, -0.3); fx.add(pen(0.5, 1.0, 6), 34.6, 0.012, 0.4)
fx.add(pen(1.45, 1.0, 5), 35.36, 0.050, 0.1); fx.add(paper(1.0, 0.25), 35.32, 0.024, -0.2); fx.add(shaped(crowd(1.7, 0.9, 22), [(0, .3), (1.7, .6)]), 35.3, 0.009, 0.3)
# 17. the famous picture
fx.add(shutter(1.0), 36.94, 0.110); fx.add(fade(paper(1.0, 0.3), 0.02, 0.2), 37.02, 0.036); fx.add(low(rumble(1.3, 1.0, 15, 120), 200), 36.98, 0.030)
# 18. the crater, today
fx.add(W0(2.5, 29, 400), 38.3, 0.044, -0.2); fx.add(fade(waves(2.4, 1.0, 1.9, 17, 1700), 0.3, 0.2), 38.35, 0.028, 0.3); [fx.add(gull(1.0, 0.42), a, 0.011, p) for a, p in ((38.6, .5), (39.9, -.5))]; fx.add(shaped(whoosh(0.8, 1.0), [(0, .1), (.4, 1), (.8, 0)]), 38.75, 0.024); fx.add(tap(1.0), 39.5, 0.024, 0.4); fx.add(fade(motor(2.2, 34, 1.0, 12, 90, 900, .04), 0.3, 0.3), 38.4, 0.006, 0.6)
# 19. the shore at dusk
fx.add(fade(waves(6.0, 1.0, 3.0, 18, 1800), 0.4, 0.6), 40.6, 0.036, 0.1); fx.add(fade(crackle(5.6, 1.0, 5, 38), 0.4, 0.5), 40.8, 0.004, -0.3); fx.add(gull(1.0, 0.42), 41.4, 0.007, 0.6); fx.add(silk(0.4, 1.0, 104), 44.0, 0.014)
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.0), (46.42, 1.0), (46.62, 0.0), (46.8, 0.0)]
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
# ---- the tune, in beats, C minor: a rising fourth, two steps further, and back
TA = [('G3', 0, 1), ('C4', 1, 2), ('D4', 3, 1), ('D#4', 4, 2), ('D4', 6, 1), ('A#3', 7, 1), ('C4', 8, 3)]
TB = [('C4', 0, 1), ('F4', 1, 2), ('G4', 3, 1), ('G#4', 4, 2), ('G4', 6, 1), ('D#4', 7, 1), ('D4', 8, 3)]
TC = [('G3', 0, 1), ('C4', 1, 2), ('D4', 3, 1), ('E4', 4, 2), ('G4', 6, 1), ('F4', 7, 1), ('E4', 8, 2), ('D4', 10, 1), ('C4', 11, 4)]
up = lambda seq, o=1: [(q[:-1] + str(int(q[-1]) + o), b, d) for q, b, d in seq]
# 1. dark water: a low fifth, three notes, and a clock; the light comes and everything else stops
sq(['C2', 'G2'], 0.0, 1.5, 0.34, 0.03, 0.12, 900); pn([('G3', 0, .8), ('C4', 1, .8), ('D4', 2, .8)], 0.06, 0.42, 0.40, 0.1, 1.8); [put(timp(hz('C2') * 2, 0.24 + .05 * j), 0.0 + .43 * j) for j in range(3)]; put(swell_cym(0.8, 0.22), 0.55); put(rev_cymbal(0.8, 0.12), 0.55)
put(tremolo(['G5', 'G#5', 'D6'], 4.0, 0.15, 13, 6500, 0.05, 0.5), 1.36); put(pad(['C3', 'G3', 'D#4', 'G4'], 3.9, 0.26, 0.10, 0.4), 1.36); cel([('G5', 0, 1.0), ('D6', 1, .8), ('D#6', 2, .7)], 1.38, 0.18, 0.22)
# 2. the goggles: one held chord leaning harder and harder
ost(2.6, 5.08, ['C2', 'C2', 'G#1', 'G1'], 0.155, 0.22, 1.1, (0, 0, 12, 0, 0, 13, 12, 0), 1400); sq(['G#2', 'D#3', 'B3'], 3.7, 1.4, 0.24, 0.9, 0.04, 1900); hn([('G3', 0, 1), ('C4', 1, 1), ('D4', 2, 1), ('G#4', 3, 1.5)], 3.0, 0.24, 0.46); put(riser(1.4, 0.14, 250, 5000), 3.7)
put(boom(2.6, 0.72, 54, 26), 5.10); put(brass(['C2', 'G2', 'D#3', 'G3', 'D4'], 1.3, 0.50, 0.03, 0.4, 2400), 5.10); put(cymbal(0.20, 2.4), 5.10); [put(timp(hz('C2') * 2, g), 5.10 + a) for a, g in ((0, .6), (.32, .3), (.64, .36))]; sq(['C2', 'G2', 'C3', 'D#3'], 5.10, 1.1, 0.40, 0.02, 0.35, 2200)
# 3. a name on a folder: plucked, low, careful
arp([['C3', 'G3', 'D#3', 'G3'], ['G#2', 'D#3', 'C3', 'D#3'], ['F2', 'C3', 'G#2', 'C3']], 6.26, 0.165, 0.30); put(bassoon(hz('C3'), .5, .16), 6.26); put(bassoon(hz('D3'), .28, .14), 6.80); put(bassoon(hz('D#3'), .6, .16), 7.10); sq(['C3', 'G3'], 6.25, 1.0, 0.13, 0.2, 0.3, 1300); sq(['F2', 'C3', 'G#3'], 7.3, 0.95, 0.15, 0.2, 0.2, 1400)
# 4. the pin; and then height
pn([('G3', 0, .7), ('C4', 1, .7), ('D4', 2, .7), ('D#4', 3, .8)], 8.28, 0.30, 0.24, 0.1); put(pad(['G#2', 'D#3', 'G3', 'C4'], 1.7, 0.22, 0.3, 0.3), 8.25); put(timp(hz('C2') * 2, 0.36), 9.24); hrp(['G#2', 'D#3', 'G#3', 'C4', 'D#4', 'G4', 'C5', 'D#5'], 9.72, 0.06, 0.19); sq(['G#2', 'D#3', 'C4', 'G4'], 9.75, 1.3, 0.26, 0.2, 0.3, 2100); tune(vln, [('D#5', 0, 2), ('D5', 2, 1), ('A#4', 3, 1.4)], 9.95, 0.20, 0.30, 0.15)
# 5. the island at work: a dry side drum, busy strings, a horn that already knows
ost(11.24, 13.78, ['C3', 'C3', 'G#2', 'A#2', 'G2'], 0.135, 0.22, 0.2, (0, 7, 12, 7), 1700); [put(tabor(0.085 * (1.4 if j % 4 == 0 else .75), j % 4 == 2, j), 11.24 + 0.135 * j, 1.0, 0.25) for j in range(18)]; tune(horn, [('C4', 0, 1.5), ('D4', 1.5, .5), ('D#4', 2, 2), ('G3', 4, 1), ('A#3', 5, 1.4)], 11.45, 0.24, 0.36, -0.2); sq(['C3', 'G3', 'D#4'], 11.22, 1.2, 0.15, 0.1, 0.2, 1700); sq(['G2', 'D3', 'A#3'], 12.7, 1.05, 0.17, 0.1, 0.1, 1800)
# 6. a school tune, a shade too slow; and the floor goes
cel([('C5', 0, .9), ('E5', 1, .8), ('G5', 2, .9), ('E5', 3, .8), ('F5', 4, .9), ('D5', 5, .8), ('B4', 6, .9)], 13.86, 0.24, 0.17); [put(pizz(hz(q), 0.26), 13.86 + 0.34 * j) for j, q in enumerate(['C3', 'G2', 'G#2'])]; put(tremolo(['B3', 'C4', 'F#4'], 0.95, 0.16, 12, 2600, 0.7, 0.03), 14.42); put(swell_cym(0.9, 0.24), 14.52); put(rev_cymbal(0.9, 0.16), 14.52)
# 7. fifteen megatons
X = 15.62
put(tremolo(['C6', 'G6'], 0.24, 0.10, 14, 8000, 0.01, 0.05), 15.44); put(boom(3.4, 1.0, 56, 25), X); put(cymbal(0.32, 3.2), X); [put(timp(hz('C2') * 2, g), X + a) for a, g in ((0, .75), (.36, .4), (.72, .5), (1.08, .4), (1.44, .55), (1.8, .42), (2.16, .55))]
put(brass(['C2', 'G2', 'C3', 'D#3', 'G3', 'C4'], 1.0, 0.72, 0.02, 0.2, 2900), X); put(brass(['G#1', 'D#2', 'C3', 'D#3', 'G#3', 'C4'], 0.75, 0.66, 0.03, 0.2, 2800), X + 1.08); put(brass(['F2', 'C3', 'G#3', 'C4', 'F4'], 0.5, 0.60, 0.03, 0.15, 2800), X + 1.80); put(brass(['G1', 'G2', 'D3', 'B3', 'F4'], 0.6, 0.62, 0.03, 0.25, 2800), X + 2.24)
tune(horn, [('G3', 0, 1), ('C4', 1, 2), ('D4', 3, 1), ('D#4', 4, 2), ('G4', 6, 2)], X + 0.02, 0.62, 0.36, -0.15); tune(vln, [('G4', 0, 1), ('C5', 1, 2), ('D5', 3, 1), ('D#5', 4, 2), ('G5', 6, 2)], X + 0.02, 0.42, 0.36, 0.15); ost(X, 18.46, ['C2', 'C2', 'G#1', 'F1', 'G1'], 0.12, 0.34, 0.1, (0, 12, 0, 12), 2100)
# 8. what is left hangs in the air
put(tremolo(['D5', 'G5', 'G#5'], 2.4, 0.10, 8, 5200, 0.3, 0.5), 18.42); put(pad(['C2', 'G2', 'D3', 'D#3'], 2.7, 0.30, 0.2, 0.5), 18.42); tune(horn, [('D#4', 0, 2), ('D4', 2, 1), ('A#3', 3, 2)], 18.95, 0.22, 0.36, -0.2); [put(harp(hz(q), 1.6, 0.13), 19.5 + 0.31 * j, 1.0, 0.3 * (-1) ** j) for j, q in enumerate(['G5', 'D#5', 'D5', 'C5'])]
# 9. under water
put(filt(pad(['G#2', 'D#3', 'G3', 'C4'], 1.9, 0.34, 0.15, 0.4), 40, 700), 20.84); [put(filt(harp(hz(q), 1.6, 0.30), 60, 1200), 20.95 + 0.26 * j, 1.0, 0.35 * (-1) ** j) for j, q in enumerate(['C4', 'G4', 'D#4', 'D4', 'G3'])]
# 10-11. Rongelap: the tune, whole, on one piano
P = 0.375; pn([(q, b, .9) for q, b, d in cut(TA, 0, 8)], 22.52, 0.52, P, 0.05, 2.4); pn([('C2', 0, .7), ('G2', 2, .5), ('G#2', 4, .6), ('D#3', 5, .45), ('G2', 6, .6), ('D3', 7, .45)], 22.52, 0.42, P, -0.15, 2.8); put(pad(['C3', 'G3', 'D#4'], 1.5, 0.12, 0.5, 0.4), 22.6); put(pad(['G#2', 'D#3', 'C4'], 1.5, 0.13, 0.4, 0.4), 24.0)
# 12. leaving: strings take it up
S1 = 0.23; tune(vln, cut(TA, 0, 8), 25.42, 0.40, S1, 0.12); tune(horn, [('C3', 0, 4), ('G#2', 4, 4)], 25.42, 0.22, S1, -0.3); sq(['C2', 'G2', 'D#3', 'G3'], 25.40, 1.0, 0.30, 0.12, 0.2, 1700); sq(['G#1', 'D#2', 'C3', 'G#3'], 26.34, 0.98, 0.32, 0.10, 0.2, 1800)
# 13-14. a boat, a harbour: the second half, lower and more tired
S2 = 0.285; arp([['F2', 'C3', 'G#3', 'C3'], ['F2', 'C3', 'G#3', 'C3'], ['D#2', 'G2', 'D#3', 'G2'], ['G2', 'D3', 'B3', 'D3']], 27.30, S2 / 2, 0.26, harp, 0.3); tune(horn, cut(TB, 0, 8), 27.30, 0.34, S2, -0.1); sq(['F2', 'C3', 'G#3'], 27.28, 1.15, 0.22, 0.12, 0.2, 1500); sq(['D#2', 'A#2', 'G3'], 28.45, 1.1, 0.22, 0.12, 0.2, 1500)
pn([('D4', 0, .8), ('D#4', 1, .7), ('D4', 2, .7), ('C4', 3, .7), ('B3', 4, .8), ('C4', 5, .6), ('D4', 6, .7)], 29.62, 0.36, 0.31, 0.1, 2.0); sq(['G2', 'D3', 'G3'], 29.6, 1.1, 0.19, 0.2, 0.25, 1300); sq(['G#2', 'D#3', 'C4'], 30.72, 1.1, 0.21, 0.2, 0.15, 1500); put(swell_cym(0.8, 0.13), 31.05)
# 15. the march: many feet, one rhythm
M = 0.31; ost(31.86, 33.72, ['C2', 'D#2', 'F2', 'G2'], M / 2, 0.32, 0.5, (0, 0, 12, 0), 1900); [put(field(0.22 + .03 * j), 31.86 + M * j) for j in range(6)]; [put(tabor(0.13, j % 2 == 1, j), 31.86 + M / 2 * j, 1.0, 0.25) for j in range(12)]; put(brass(['C3', 'G3', 'D#4'], 0.8, 0.40, 0.03, 0.2, 2400), 31.86); put(brass(['G2', 'D3', 'B3', 'G4'], 0.55, 0.42, 0.03, 0.15, 2500), 33.10); tune(horn, [('G3', 0, 1), ('C4', 1, 1), ('D4', 2, 1), ('D#4', 3, 1), ('G4', 4, 2)], 31.86, 0.44, M, -0.15); put(boom(1.6, 0.36, 55, 30), 31.86)
# 16. a needle; then the names, one line at a time
put(tremolo(['C4', 'F#4', 'G4'], 1.55, 0.13, 11, 2600, 0.5, 0.15), 33.74); [put(pizz(hz(q), 0.30), 33.80 + 0.31 * j, 1.0, 0.2 * (-1) ** j) for j, q in enumerate(['C3', 'G2', 'F#2', 'G2', 'C2'])]
arp([['G#2', 'D#3', 'G#3', 'C4'], ['A#2', 'F3', 'A#3', 'D4'], ['B2', 'F3', 'G3', 'D4']], 35.32, 0.135, 0.30); sq(['G#2', 'D#3', 'C4'], 35.3, 0.6, 0.22, 0.06, 0.12, 1900); sq(['A#2', 'F3', 'D4'], 35.86, 0.58, 0.26, 0.06, 0.12, 2100); sq(['G2', 'D3', 'B3', 'G4'], 36.40, 0.52, 0.31, 0.06, 0.03, 2400); tune(vln, [('C5', 0, 1), ('D5', 1, 1), ('D#5', 2, 1), ('F5', 3, 1), ('G5', 4, 1.2)], 35.34, 0.30, 0.31, 0.15); put(swell_cym(1.0, 0.24), 35.92)
# 17. one photograph
put(boom(2.2, 0.52, 54, 27), 36.95); put(brass(['C2', 'G2', 'C3', 'D#3'], 0.8, 0.34, 0.03, 0.4, 1900), 36.95); put(pad(['C2', 'G2', 'D#3', 'D4'], 1.7, 0.26, 0.05, 0.4), 36.97); pn([('G4', 0, .8), ('D#4', 1, .7), ('D4', 2, .7)], 37.2, 0.34, 0.36, 0.1)
# 18. seventy years of water over it
hrp(['G#2', 'D#3', 'G3', 'C4', 'D#4', 'G4', 'A#4', 'D#5'], 38.42, 0.075, 0.20, 2.0); sq(['G#2', 'D#3', 'C4', 'G4'], 38.4, 1.2, 0.24, 0.3, 0.3, 1900); sq(['A#2', 'F3', 'D4', 'G4'], 39.55, 1.15, 0.26, 0.25, 0.25, 2000); tune(horn, [('D#4', 0, 2), ('F4', 2, 1), ('G4', 3, 2.4)], 38.6, 0.26, 0.36, -0.2)
# 19. every March 1: the tune at last in the major, and a bell
E = 0.42; pn([(q, b, .85) for q, b, d in TC], 40.72, 0.44, E, 0.05, 2.8); tune(vln, [('C5', 1, 2), ('D5', 3, 1), ('E5', 4, 2), ('G5', 6, 1), ('F5', 7, 1), ('E5', 8, 2), ('D5', 10, 1), ('C5', 11, 1.6)], 40.72, 0.24, E, 0.15)
sq(['C2', 'G2', 'E3'], 40.70, 1.75, 0.22, 0.4, 0.35, 1500); sq(['F2', 'C3', 'A3'], 42.40, 1.3, 0.24, 0.3, 0.3, 1600); sq(['G2', 'D3', 'B3'], 43.66, 1.2, 0.25, 0.3, 0.3, 1700); sq(['C2', 'G2', 'C3', 'E3', 'G3'], 44.9, 1.75, 0.30, 0.3, 0.7, 1900); tune(horn, [('E3', 4, 3), ('G3', 8, 2), ('G3', 10, 1), ('E3', 11, 3)], 40.72, 0.20, E, -0.25); put(pbell(hz('C5'), 2.6, 0.17), 44.90); put(harp(hz('C3'), 2.0, 0.24), 45.34); put(harp(hz('G3'), 2.0, 0.22), 45.50); put(harp(hz('E4'), 2.0, 0.20), 45.66)
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.1), (1.3, 1.2), (2.5, 1.0), (4.6, 1.1), (5.1, 1.08), (6.1, 1.2), (6.4, 1.1), (15.4, 1.15), (15.6, 1.22), (17.4, 1.12), (17.7, 1.4), (18.6, 1.15), (25.4, 1.2), (31.8, 1.25), (33.7, 1.3), (36.9, 1.3), (38.4, 1.15), (43.9, 1.15), (44.8, 1.35), (46.35, 1.1), (46.65, 0.0), (46.8, 0.0)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
OUT = [(-0.3, 6.25, 1), (9.7, 13.85, .9), (15.2, 20.9, .8), (22.4, 33.8, 1), (35.25, 37.0, .8), (38.3, 46.5, .9)]; bed(air(70, 650), OUT, 0.0056, -0.35); bed(air(90, 1400), OUT, 0.0038, 0.35)   # open air
INS = [(6.15, 9.8, 1), (13.75, 15.4, 1), (20.8, 22.5, .8), (33.7, 35.35, 1), (36.9, 38.45, .6)]; bed(air(60, 420), INS, 0.0050, 0.1)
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


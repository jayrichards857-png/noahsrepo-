# ================= THE PEPSI JET: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, in E. A big, silly mid-1990s guitar-and-synth swagger belongs to the jet. The plan to buy it gets the same tune on
# tiptoe (clavinet, plucked bass, bassoon), the courts hear it slow and minor, and it comes back as one lonely electric piano on an empty lawn.
# (It does not quote any real advert, jingle or film music.)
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
def turbine(d, pts, whine, vel=1.0, seed=3):   # a jump jet standing on its own exhaust: a wide roar that tears, a low push, two whistling fans
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); tear = .72 + .28 * np.abs(filt(r.standard_normal(n), 14, 60)) / .06
    roar = norm(filt(r.standard_normal(n), 70, 1500) * tear.clip(0, 1.8)) + .55 * norm(filt(r.standard_normal(n), 1500, 6000)) * tear.clip(0, 1.8) + .7 * norm(filt(r.standard_normal(n), 28, 110))
    wf = np.interp(t, *zip(*whine)); w = .060 * np.sin(2 * np.pi * np.cumsum(wf * (1 + .003 * np.sin(2 * np.pi * 7 * t))) / SR) + .038 * np.sin(2 * np.pi * np.cumsum(wf * 1.507) / SR)
    return vel * norm(roar + 2.0 * w) * np.interp(t, *zip(*pts))
def bikes(vel=1.0, seed=4):   # five bicycles going down like dominoes: spokes, bells, one long rattle
    r = np.random.default_rng(seed); n = int(1.5 * SR); x = np.zeros(n)
    for k in range(5):
        a = .06 + .17 * k
        for _ in range(7): i = int((a + abs(r.normal(0, .06))) * SR); m = min(int(.5 * SR), n - i); tm = tt(m); f = r.uniform(700, 3600); x[i:i + m] += r.uniform(.2, .8) * np.sin(2 * np.pi * f * tm) * np.exp(-tm * r.uniform(9, 26))
        i = int((a + .03) * SR); m = min(int(.2 * SR), n - i); tm = tt(m); x[i:i + m] += 1.1 * filt(r.standard_normal(m), 150, 3500) * np.exp(-tm * 34)
        i = int((a + .10) * SR); m = min(int(.7 * SR), n - i); tm = tt(m); x[i:i + m] += .35 * np.sin(2 * np.pi * r.uniform(2050, 2700) * tm) * np.exp(-tm * 6) * (.6 + .4 * np.sin(2 * np.pi * 31 * tm))
    return vel * norm(x)
def fizz(d=.7, vel=1.0, seed=5): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 3500, 13000) * (np.exp(-t * 6) + .10) * (.6 + .8 * r.random(n))) * seg(n, .003, .2)
def disc(vel=1.0, f=2300):   # a little plastic point dropping into a glass jar
    n = int(.45 * SR); t = tt(n); x = np.sin(2 * np.pi * f * t) * np.exp(-t * 16) + .5 * np.sin(2 * np.pi * f * 1.62 * t) * np.exp(-t * 22) + .6 * filt(np.random.default_rng(int(f)).standard_normal(n), 1500, 7000) * np.exp(-t * 150)
    for k, dt in enumerate((.075, .125)): i = int(dt * SR); x[i:] += (.45 - .18 * k) * np.sin(2 * np.pi * f * (1.05 + .07 * k) * t[:n - i]) * np.exp(-t[:n - i] * 26)
    return vel * norm(x)
def glassy(d, vel=1.0, seed=6, rate=16):   # hundreds of bottles shifting against each other
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n + 9000)
    for _ in range(int(rate * d)): i = r.integers(0, max(1, n)); m = 8000; tm = tt(m); f = r.uniform(1500, 4200); x[i:i + m] += r.uniform(.15, 1) ** 1.5 * (np.sin(2 * np.pi * f * tm) * np.exp(-tm * r.uniform(24, 60)) + .5 * np.sin(2 * np.pi * f * 1.71 * tm) * np.exp(-tm * 60))
    return vel * norm(x[:n]) * seg(n, .02, .15)
def tvclick(vel=1.0, seed=7): r = np.random.default_rng(seed); n = int(.7 * SR); t = tt(n); return vel * norm(1.2 * filt(r.standard_normal(n), 600, 5000) * np.exp(-t * 170) + .5 * np.sin(2 * np.pi * 95 * t) * np.exp(-t * 14) + .22 * filt(r.standard_normal(n), 3000, 11000) * np.exp(-t * 7))
def ding(vel=1.0, f=2350): n = int(0.9 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9))
def popx(vel=1.0, f=520): n = int(.13 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * t / .13)) / SR) * np.exp(-t * 26)) * np.minimum(1, t / .003)
def motor(d, vel=1.0, f=170): n = int(d * SR); t = tt(n); ff = f * (.8 + .4 * np.clip(t / d, 0, 1)); s = 2 * ((np.cumsum(ff) / SR) % 1) - 1; return vel * norm(filt(s, 200, 2600) * .6 + .5 * filt(np.random.default_rng(8).standard_normal(n), 600, 3200)) * seg(n, .03, .05)
def tinny(x): return norm(filt(x, 380, 3300, 2))   # out of a television speaker
def tear(d=.26, vel=1.0, seed=9): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 1800, 9500) * (r.random(n) > .45) * np.interp(t, [0, d * .7, d], [.4, 1, .2])) * seg(n, .004, .03)
def mailbox(vel=1.0, seed=10): r = np.random.default_rng(seed); n = int(.9 * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((148, 1, 10), (263, .7, 13), (417, .5, 16), (693, .35, 20), (1180, .2, 26))) + .8 * filt(r.standard_normal(n), 200, 3000) * np.exp(-t * 48))
def traffic(d, vel=1.0, seed=11): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 45, 380) * (.6 + .4 * np.sin(2 * np.pi * .31 * t + seed)) + .25 * filt(r.standard_normal(n), 380, 1600) * (.5 + .5 * np.sin(2 * np.pi * .43 * t)))
def passby(d=1.8, vel=1.0, seed=12): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); e = np.exp(-((t - d / 2) / (d * .2)) ** 2); return vel * norm((filt(r.standard_normal(n), 60, 900) + .4 * filt(r.standard_normal(n), 900, 4000) * e) * e)
def crick(d, vel=1.0, seed=13): n = int(d * SR); t = tt(n); g = np.clip(np.sin(2 * np.pi * 15 * t), 0, 1) * (np.sin(2 * np.pi * .8 * t + seed) > -.2); return vel * norm(np.sin(2 * np.pi * 4300 * t) * filt(g.astype(float), None, 90))
cheer = lambda d, seed, pts: shaped(crowd(d, 1.0, seed), pts)
walla = lambda d, seed: fade(murmur(d, 1.0, seed, 9), .15, .25)
# 1. a jet over the lawn, coming down
fx.add(turbine(3.0, [(0, .55), (1.2, 1), (2.7, .85), (2.92, .5), (3.0, 0)], [(0, 3100), (3, 2350)], 1.0, 3), 0.0, .115, .1); fx.add(shaped(rustle(2.9, 1.0, 60, 1800, 8000, 3), [(0, .3), (1.4, 1), (2.9, .4)]), 0, .020, -.3); flutter(.2, 9, .28, .016, 5); fx.add(paper(1.0, .3), .06, .040, -.1); fx.add(paper(.8, .24), 1.5, .018, -.1)
# 2. rejected
fx.add(shaped(whoosh(.28, 1.0), [(0, .2), (.22, 1), (.28, .2)]), 2.94, .045, .3); fx.add(stampx(1.0), 3.20, .200, .05); fx.add(low(thud(1.0, 21, 90), 500), 3.20, .130); fx.add(paper(1.0, .2), 3.36, .020, .1); fx.add(creak(.25, 1.0, 230, 21), 3.72, .008, .4)
# 3. up the steps
[fx.add(low(boot(1.0, 60 + j), 1500), 4.16 + .235 * j, .040 * (.8 + .4 * hsh(j, 2)), -.15 + .3 * (j % 2)) for j in range(6)]; fx.add(fade(traffic(1.5, 1.0, 11), .06, .12), 4.08, .040, -.3); fx.add(passby(1.4, 1.0, 12), 4.15, .022, .5)
# 4. the corner store
fx.add(ding(1.0, 1568), 5.56, .012, .5); fx.add(ding(1.0, 1244), 5.74, .012, .5); fx.add(fade(low(wind(2.3, 1.0, 30, 120), 260), .1, .15), 5.5, .018); fx.add(walla(2.3, 31), 5.5, .007, .4); fx.add(glassy(1.1, 1.0, 14, 5), 6.4, .009, .5); fx.add(soft(1.0, 40), 6.0, .010, .4); fx.add(soft(1.0, 41), 6.5, .010, .4)
# 5. points into the jar
[fx.add(disc(1.0, f), a, .062, .05) for a, f in ((8.45, 2093), (9.0, 2349), (9.5, 2637), (9.95, 3136))]; fx.add(fizz(.75, 1.0, 5), 7.88, .024, -.3); fx.add(popx(1.0, 340), 7.86, .020, -.3); fx.add(fizz(.6, 1.0, 6), 9.15, .013, .4); fx.add(silk(.4, 1.0, 62), 8.2, .010, .2); fx.add(silk(.4, 1.0, 63), 9.3, .010, -.2)
# 6. the prizes pop up
[(fx.add(popx(1.0, f), a, .060, q), fx.add(low(thud(1.0, 40 + int(f), 210), 1300), a + .13, .030, q)) for a, f, q in ((10.24, 440, -.4), (10.60, 554, 0), (10.95, 659, .4))]; fx.add(paper(1.0, .3), 10.14, .024)
# 7. the television
fx.add(tvclick(1.0), 11.86, .070, .05); fx.add(tinny(turbine(2.7, [(0, .15), (1.0, .5), (2.2, 1), (2.7, 1)], [(0, 2500), (2.7, 2900)], 1.0, 8)), 11.98, .050, .05); fx.add(tinny(cheer(2.2, 9, [(0, .1), (1.0, 1), (2.2, .5)])), 12.3, .018, .05); fx.add(silk(.4, 1.0, 64), 12.2, .012, -.4); fx.add(shaped(whoosh(.9, 1.0), [(0, .1), (.7, 1), (.9, .5)]), 13.62, .040)
# 8. the landing
fx.add(turbine(3.1, [(0, .75), (.5, 1), (1.4, .95), (1.75, .45), (2.6, .16), (3.1, 0)], [(0, 3000), (1.4, 2600), (3.1, 900)], 1.0, 12), 14.44, .118, .15); fx.add(bikes(1.0, 4), 14.86, .070, -.35); fx.add(shaped(rustle(1.7, 1.0, 90, 1500, 8000, 14), [(0, .5), (.6, 1), (1.7, .3)]), 14.46, .030, .2); flutter(14.6, 10, .13, .020, 8); fx.add(cheer(1.6, 11, [(0, .3), (.5, 1), (1.6, .3)]), 14.5, .030, .3); fx.add(boom(1.3, 1.0, 60, 32), 14.50, .070)
# 9. the canopy slides back
fx.add(motor(.55, 1.0), 16.05, .026, .1); fx.add(low(thud(1.0, 23, 180), 1500), 16.60, .050, .1); fx.add(cheer(1.4, 13, [(0, 0), (.6, 1), (1.4, .5)]), 16.4, .020, -.4)
# 10. the price tag
fx.add(clink(1.0, 3), 17.56, .026, .2); [fx.add(creak(.22, 1.0, 420, 30 + j), 17.9 + .75 * j, .006, .25) for j in range(3)]; fx.add(low(thud(1.0, 25, 150), 900), 18.10, .060, .2); [fx.add(lark(1.0, .8, s), a, .006, q) for s, a, q in ((3, 18.6, -.5), (5, 19.6, .5))]; fx.add(walla(2.8, 33), 17.55, .006, .5)
# 11. an idea
fx.add(paper(1.0, .3), 20.55, .020, .1); fx.add(creak(.3, 1.0, 210, 26), 21.0, .010, -.2); fx.add(ding(1.0, 2093), 21.22, .026, -.2); fx.add(ding(1.0, 2637), 21.30, .018, -.2)
# 12. the bottle mountain
fx.add(glassy(2.6, 1.0, 16, 26), 22.38, .040, .1); fx.add(shaped(whoosh(1.9, 1.0), [(0, .1), (.8, 1), (1.9, .2)]), 22.6, .030); fx.add(shaped(low(wind(2.5, 1.0, 26, 240), 600), [(0, .2), (1.4, 1), (2.5, .5)]), 22.42, .030); fx.add(fizz(.6, 1.0, 9), 22.5, .014, .2)
# 13. bundles on the table
[fx.add(low(tap(1.0), 1900), 25.1 + 1.35 * (i / 70) ** .9 + .16, .034 * (.7 + .5 * hsh(i, 4)), .3 * (-1) ** i) for i in range(0, 70, 3)]; [fx.add(paper(1.0, .14), 25.15 + .21 * j, .012, -.3 + .1 * j) for j in range(7)]; fx.add(shaped(low(crackle(2.0, 1.0, 14), 3000), [(0, 1), (2.0, 1)]), 25.0, .008, -.6); fx.add(low(thud(1.0, 27, 120), 700), 26.50, .050)
# 14. in the post
fx.add(creak(.22, 1.0, 330, 29), 27.42, .020, -.2); fx.add(paper(1.0, .2), 27.62, .020, -.1); fx.add(mailbox(1.0), 27.86, .090, -.2); [fx.add(lark(1.0, .8, s), a, .008, q) for s, a, q in ((3, 27.2, .5), (5, 27.9, -.5))]; fx.add(shaped(rustle(1.3, 1.0, 30, 1500, 6000, 17), [(0, .5), (1.3, .5)]), 27.08, .006, .5)
# 15. the check
fx.add(tear(.24, 1.0), 28.43, .036, .1); fx.add(paper(1.0, .3), 28.66, .034); fx.add(creak(.3, 1.0, 200, 24), 29.95, .010, .3); fx.add(cheer(.55, 17, [(0, 0), (.12, 1), (.55, 0)]), 29.80, .012, .3); fx.add(paper(1.0, .16), 30.05, .012)
# 16. the letter
fx.add(paper(1.0, .3), 30.70, .036); fx.add(stampx(1.0), 31.12, .040, .05); fx.add(paper(1.0, .2), 31.7, .012)
# 17. not a prize
[fx.add(shaped(whoosh(.36, 1.0), [(0, .3), (.2, 1), (.36, .2)]), a, .020, .3) for a in (32.55, 33.10)]; fx.add(low(popx(1.0, 200), 900), 32.98, .060, .2); fx.add(low(popx(1.0, 150), 900), 33.12, .060, .2); [fx.add(silk(.2, 1.0, 66 + j), 32.7 + .32 * j, .010, 0) for j in range(4)]
# 18. so he sued
fx.add(paper(1.0, .25), 34.62, .024, .1); fx.add(low(thud(1.0, 28, 170), 2200), 34.92, .110, .1); fx.add(paper(1.0, .2), 34.94, .030, .1); fx.add(shaped(whoosh(.3, 1.0), [(0, .2), (.24, 1), (.3, .2)]), 35.20, .030, .3); fx.add(stampx(1.0), 35.48, .170, .15); fx.add(low(thud(1.0, 29, 95), 500), 35.48, .070)
# 19. the judge; the public; the television on its trolley
fx.add(paper(1.0, .3), 36.2, .020); fx.add(paper(1.0, .3), 37.0, .012); fx.add(walla(1.8, 71), 35.9, .0045, -.4); fx.add(walla(1.7, 72), 37.68, .010, .2); [fx.add(silk(.24, 1.0, 70 + j), 37.8 + .3 * j, .010, -.4 + .2 * j) for j in range(5)]; fx.add(creak(.3, 1.0, 180, 31), 38.6, .010, -.3)
fx.add(tvclick(1.0), 39.40, .024, .4); fx.add(tinny(turbine(2.1, [(0, .4), (.8, 1), (2.1, .3)], [(0, 2900), (2.1, 2300)], 1.0, 15)), 39.42, .018, .45); fx.add(cheer(.9, 19, [(0, 0), (.3, 1), (.9, 0)]), 40.62, .012, -.3)
# 20. back up the steps
[fx.add(low(boot(1.0, 80 + j), 1500), 41.52 + .217 * j, .040 * (.8 + .4 * hsh(j, 3)), -.15 + .3 * (j % 2)) for j in range(5)]; fx.add(fade(traffic(1.05, 1.0, 16), .06, .12), 41.46, .040, .3); fx.add(passby(1.0, 1.0, 14), 41.5, .022, -.5)
# 21. affirmed
fx.add(creak(.3, 1.0, 190, 33), 42.6, .010, .3); fx.add(walla(.8, 73), 42.42, .005); fx.add(stampx(1.0), 43.40, .170, .05); fx.add(low(thud(1.0, 30, 85), 500), 43.40, .130); fx.add(paper(1.0, .2), 43.6, .018)
# 22. an empty landing pad and a paper aeroplane
fx.add(shaped(low(wind(1.6, 1.0, 27, 260), 700), [(0, .3), (.8, 1), (1.6, .6)]), 44.08, .030); fx.add(shaped(silk(1.4, 1.0, 75), [(0, .2), (.8, 1), (1.4, .1)]), 44.12, .018, -.3); fx.add(tap(1.0), 45.56, .022, 0); fx.add(paper(1.0, .14), 45.57, .018); fx.add(lark(1.0, .8, 3), 44.5, .008, .5)
# 23. or is it?
fx.add(turbine(3.95, [(0, .30), (1.4, .42), (1.9, 1), (2.9, .9), (3.7, .25), (3.95, 0)], [(0, 2300), (1.6, 2700), (3.95, 3300)], 1.0, 18), 45.64, .070, .2); fx.add(paper(1.0, .22), 46.86, .024, .1); fx.add(fade(crick(3.8), .3, .5), 45.7, .003, -.5); flutter(47.2, 5, .3, .012, 11)
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.0), (48.7, 1.0), (49.4, 0.0), (49.6, 0.0)]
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

def gtr(notes, d, v=0.2, drive=5.0, mute=False, tone=3600, seed=1):   # an electric guitar through a small, hot amplifier: strings, then a soft clipper, then a speaker
    n = int((d + .06) * SR); t = tt(n); x = np.zeros(n); r = np.random.default_rng(seed)
    for k, nm in enumerate(notes):
        f = hz(nm) if isinstance(nm, str) else nm; fr = f * (1 + .0022 * np.sin(2 * np.pi * 5.4 * t) * np.clip((t - .18) / .2, 0, 1)) * (1 + .006 * np.exp(-t * 60)); ph = np.cumsum(fr) / SR + r.uniform(0, 1)
        x += (2 * (ph % 1) - 1) * .7 + .5 * np.sign(np.sin(2 * np.pi * ph * 1.0012))
    x = filt(x / len(notes) ** .5, 85, 2600, 2) * (np.exp(-t * (26 if mute else 1.1))) + .5 * filt(r.standard_normal(n), 900, 5000) * np.exp(-t * 240)
    y = np.tanh(x * drive) - .18 * np.tanh(x * drive) ** 2; return v * norm(filt(y, 95, tone, 2)) * np.minimum(1, t / .002) * np.clip((d + .06 - t) / .06, 0, 1)
def pw(root, at, d, v=.3, mute=False, pan=0.0, third=None):   # a power chord, doubled left and right
    f = hz(root); ns = [f, f * 1.4983, f * 2] + ([f * third] if third else [])
    put(gtr(ns, d, v, 5.5, mute, 3400, 1), at, 1.0, -.62 + pan); put(gtr([q * 1.003 for q in ns], d, v * .95, 5.0, mute, 3000, 2), at + .008, 1.0, .62 + pan)
def lead(seq, t0, bt, v=.25, oct_=1.0, pan=.1, leg=.95):   # the jet's tune: guitar with a bright synthesizer brass on top
    for q, s, d in seq: put(gtr([hz(q) * oct_], d * bt * leg, v, 3.2, False, 4600, 3), t0 + s * bt, .8, pan); put(brass([hz(q) * oct_], d * bt * leg, v * .9, .015, .06, 4600), t0 + s * bt, .8, -pan)
def sb(f, d=.3, v=.4, cut=900, pop=False):   # a slapped bass
    n = int((d + .04) * SR); t = tt(n); ph = np.cumsum(np.full(n, f)) / SR; s = 2 * (ph % 1) - 1; x = filt(s, 35, 300, 2) + filt(s, 200, cut * 2.4, 2) * np.exp(-t * 16) * (1.3 if pop else .7) + (.6 if pop else .2) * filt(np.random.default_rng(4).standard_normal(n), 1200, 6000) * np.exp(-t * 160)
    return v * norm(x) * np.minimum(1, t / .003) * np.exp(-t * 2.2) * np.clip((d + .04 - t) / .04, 0, 1)
def bass(seq, t0, bt, v=.42): [put(sb(hz(q), d * bt * .9, v * (1.0 if not p else .8), 900, p), t0 + s * bt) for q, s, d, p in seq]
def clav(notes, d, v=.2):   # a clavinet: thin, quacking, damped
    n = int((d + .05) * SR); t = tt(n); x = np.zeros(n)
    for nm in notes: ph = np.cumsum(np.full(n, hz(nm))) / SR; x += np.where(ph % 1 < .22, 1.0, -.28)
    x = filt(x, 220, 4800, 2); q = filt(x, 700, 1500, 2) * (.4 + .9 * np.exp(-t * 22)); return v * norm(x * .5 + q) * np.exp(-t * 7) * np.minimum(1, t / .001) * np.clip((d + .05 - t) / .05, 0, 1)
def ep(f, d=2.0, v=.15):   # a glassy 1990s electric piano
    n = int(d * SR); t = tt(n); m = np.sin(2 * np.pi * f * 14 * t) * .55 * np.exp(-t * 14); return v * norm(np.sin(2 * np.pi * f * t + .9 * np.sin(2 * np.pi * f * t) * np.exp(-t * 2.4) + m) * np.exp(-t * 1.7) + .35 * np.sin(2 * np.pi * f * 1.003 * t) * np.exp(-t * 1.4)) * seg(n, .002, .25)
def eps(ch, at, d=1.6, v=.13, roll=.012): [put(ep(hz(q), d, v), at + roll * k, 1.0, -.35 + .7 * k / max(1, len(ch) - 1)) for k, q in enumerate(ch)]
def gsn(v=.3): n = int(.30 * SR); t = tt(n); return v * norm(.8 * filt(np.random.default_rng(6).standard_normal(n), 500, 9000) * np.where(t < .17, np.exp(-t * 5), np.exp(-.85) * np.exp(-(t - .17) * 60)) + np.sin(2 * np.pi * np.cumsum(185 * (1 + .5 * np.exp(-t * 60))) / SR) * np.exp(-t * 22))   # a snare in a big gated room
def kit(t0, q, n, pat, v=1.0, h=.055):   # sixteenths: k kick, s snare, g ghost, b both, o open hat; hats on the eighths
    for j in range(n):
        p = pat[j % len(pat)]; a = t0 + j * q / 4
        if p in 'kb': put(kick(.46 * v), a)
        if p in 'sb': put(gsn(.30 * v), a, 1.0, .05)
        if p == 'g': put(snap(.07 * v), a, 1.0, .1)
        if p == 'o': put(hat(.09 * v, .22), a, 1.0, .3)
        elif j % 2 == 0: put(hat(h * v * (1.3 if j % 4 == 0 else .85)), a, 1.0, .3)
def horns(ch, at, d, v=.3, b=3400): put(brass(ch, d, v, .012, .07, b), at, 1.0, -.15)
# ---- the tune, in E (4 beats each)
T1 = [('E4', 0, .5), ('B4', .5, 1.0), ('A4', 1.5, .5), ('C#5', 2, .75), ('B4', 2.75, .25), ('G#4', 3, .9)]
T2 = [('E4', 0, .5), ('B4', .5, 1.0), ('D5', 1.5, .5), ('C#5', 2, .5), ('A4', 2.5, .5), ('B4', 3, .95)]
TM = [('E4', 0, .5), ('B4', .5, 1.0), ('A4', 1.5, .5), ('C5', 2, .75), ('B4', 2.75, .25), ('G4', 3, .9)]
TN = [('E4', 0, .5), ('B4', .5, 1.0), ('D5', 1.5, .5), ('C5', 2, .5), ('A4', 2.5, .5), ('F#4', 3, .95)]
plus = lambda seq, k: [(a, b + k, d) for a, b, d in seq]
# 1. swagger: the jet over the lawn
q = .365 * 2; put(cymbal(.40, 2.2), 0.0, 1.0, .2); kit(0.0, q, 16, 'k.gkb..gk.kgb.gg', 1.0); [pw(r, a * q, d * q * .92, .34) for r, a, d in (('E2', 0, .7), ('E2', .75, .22), ('G2', 1, .7), ('A2', 1.75, .8), ('E2', 2.75, .22), ('D3', 3, .45), ('A2', 3.5, .45))]
bass([('E1', 0, .5, 0), ('E2', .75, .2, 1), ('G1', 1, .6, 0), ('A1', 1.75, .5, 0), ('A2', 2.25, .2, 1), ('E2', 2.75, .2, 1), ('D2', 3, .4, 0), ('A1', 3.5, .4, 0)], 0.0, q, .46); lead(T1, 0.02, q, .24, 1.0)
# 2. no
put(boom(1.3, 1.0, 55, 30), 3.20, .30); horns(['E3', 'A#3', 'E4', 'G4'], 3.20, .20, .42); pw('E2', 3.20, .20, .34); put(rev_cymbal(.5, .22), 2.72); [put(sb(hz(x), .12, .34), 3.56 + .14 * j) for j, x in enumerate(['E2', 'D#2', 'D2', 'C#2'])]
# 3. up the courthouse steps
q = .35; st(['A1', 'E2', 'C3', 'A3'], 4.10, .68, .34, .06, .1, 1900); st(['B1', 'F#2', 'D#3', 'B3'], 4.80, .70, .36, .06, .1, 2100); drums(4.12, 5.52, 8, 'b.s.b.ss', .26); put(timp(hz('A2'), .5), 4.12); put(timp(hz('B2'), .55), 4.82); br([('A3', 0, .9), ('C4', 1, .9), ('B3', 2, 1.6)], 4.12, q, .30, -.2)
# 4-6. 1995: a bright shop-radio groove
q = 6.2 / 14; CHD = [('E2', ['G#4', 'B4', 'E5']), ('E2', ['G#4', 'B4', 'E5']), ('C#2', ['G#4', 'C#5', 'E5']), ('A1', ['A4', 'C#5', 'E5']), ('B1', ['F#4', 'B4', 'D#5']), ('E2', ['G#4', 'B4', 'E5']), ('B1', ['F#4', 'A4', 'D#5'])]
kit(5.52, q, 56, 'k.g.s..kk.g.s.go', .72, .045)
for j, (r, ch) in enumerate(CHD):
    a = 5.52 + 2 * j * q; bass([(r, 0, .7, 0), (r[:-1] + str(int(r[-1]) + 1), .75, .2, 1), (r, 1.25, .5, 0), (r[:-1] + str(int(r[-1]) + 1), 1.75, .2, 1)], a, q, .36); eps(ch, a, 1.1, .16); eps(ch, a + .75 * q, .6, .10); [put(clav([ch[1], ch[2]], .10, .13), a + (.5 + .5 * k) * q, 1.0, .4) for k in (0, 2)]
tune(lambda f, d, v: brass([f], d, v, .015, .05, 3600), T1 + plus(T2, 4), 5.52, .22, q, .15); tune(lambda f, d, v: ep(f * 2, max(.5, d + .3), v), T1[:4] + [('G#4', 3, 1.2)], 5.52 + 8 * q, .17, q, -.1)
[put(mar(hz(x), .30), a, 1.0, p) for x, a, p in (('E5', 10.24, -.3), ('G#5', 10.60, 0), ('B5', 10.95, .3))]; hrp(['E5', 'G#5', 'B5', 'E6'], 11.05, .05, .13)
# 7. the advert: the big tune trapped in a small speaker, then out
put(pad(['E2', 'B2', 'E3', 'F#3'], 2.7, .9, .5, .3), 11.74, .22); tv = np.zeros((2, N)); q = .35
for k, x in enumerate(['E3', 'G3', 'A3', 'E3', 'D4', 'A3', 'B3']): put(gtr([hz(x), hz(x) * 1.4983], .30, .34, 5), 12.02 + .35 * k, 1.0, 0, tv)
[put(gsn(.30), 12.02 + .70 * k + .35, 1.0, 0, tv) for k in range(4)]; [put(kick(.4), 12.02 + .70 * k, 1.0, 0, tv) for k in range(4)]
tv = np.stack([filt(c, 420, 3000, 2) for c in tv]) * .62 * np.clip((14.5 - tt(N)) / .1, 0, 1); music += tv
put(riser(1.5, .5, 300, 7000), 13.02, .30); put(rev_cymbal(1.4, .45), 13.10); [put(tabor(.05 + .012 * j, True, j), 13.55 + .0594 * j, 1.0, .1) for j in range(16)]; st(['B1', 'B2', 'F#3'], 13.0, 1.45, .28, .9, .05, 1500)
# 8-9. a teenager, arriving at school
q = .375; put(cymbal(.50, 2.6), 14.5, 1.0, .25); put(kick(.6), 14.5); kit(14.5, q, 32, 'k..kb.g.k.k.b.gg', 1.05, .06); [pw(r, 14.5 + a * q, d * q * .95, .36, False, 0.0, None) for r, a, d in (('E2', 0, 1.4), ('E2', 1.5, .45), ('A2', 2, 1.4), ('B2', 3.5, .45), ('E2', 4, 1.4), ('D3', 5.5, .45), ('A2', 6, 1.0), ('B2', 7, .95))]
bass([('E1', 0, .9, 0), ('E2', 1.5, .3, 1), ('A1', 2, .9, 0), ('B1', 3.5, .4, 0), ('E1', 4, .9, 0), ('D2', 5.5, .4, 0), ('A1', 6, .8, 0), ('B1', 7, .8, 0)], 14.5, q, .46); lead(T1 + plus(T2, 4), 14.5, q, .30, 2.0 ** 0)
# 10. seven million: the groove cools to bass and clavinet, one big number
q = 2.9 / 8; kit(17.5, q, 32, 'k.g.s.gkk.g.s.g.', .62, .05); bass([('E1', 0, .8, 0), ('E2', .75, .2, 1), ('G1', 1, .4, 0), ('A1', 1.5, .8, 0), ('E2', 2.5, .2, 1), ('D2', 3, .4, 0), ('B1', 3.5, .4, 0), ('E1', 4, .8, 0), ('E2', 4.75, .2, 1), ('G1', 5, .4, 0), ('A1', 5.5, .8, 0), ('B1', 7, .8, 0)], 17.5, q, .42)
[put(clav(['E4', 'G4', 'B4'] if k % 4 < 2 else ['E4', 'A4', 'C#5'], .09, .17), 17.5 + q * (.5 + k * .75), 1.0, .35 * (-1) ** k) for k in range(10)]; horns(['E3', 'B3', 'E4', 'G#4', 'B4'], 18.10, .55, .40); put(timp(hz('E2'), .5), 18.10); put(cymbal(.26, 1.4), 18.10, 1.0, .2); horns(['E4', 'G#4', 'B4'], 19.04, .14, .28); horns(['D4', 'F#4', 'A4'], 19.23, .14, .28); horns(['E4', 'G#4', 'B4'], 19.42, .5, .32)
# 11. hang on
q = .40; pz([('E3', 0, 1), ('B3', .5, .7), ('G3', 1, .8), ('B3', 1.5, .7), ('A3', 2, 1), ('E3', 2.5, .7), ('B2', 3, .9)], 20.42, .44, q); eps(['E4', 'G4', 'B4', 'D5'], 20.42, 1.0, .14); put(celesta(hz('B5'), 1.6, .20), 21.22, 1.0, -.1); hrp(['E5', 'G#5', 'B5', 'E6', 'G#6'], 21.24, .045, .17); eps(['E4', 'G#4', 'C#5', 'E5'], 21.24, 1.4, .17); tune(clar, [('B4', 2.6, .5), ('C#5', 3.1, .5), ('E5', 3.6, 1.1)], 20.42, .20, q, .2)
# 12. a mountain of cola: everything climbs
q = .32; [put(pizz(hz(x), vel=.30 + .008 * j), 22.42 + .16 * j, 1.0, .25 * (-1) ** j) for j, x in enumerate(['E3', 'G#3', 'B3', 'E4', 'F#3', 'A3', 'C#4', 'F#4', 'G#3', 'B3', 'E4', 'G#4', 'A3', 'C#4', 'E4', 'A4'])]; st(['E2', 'B2', 'G#3'], 22.42, .66, .24, .2, .1, 1500); st(['F#2', 'C#3', 'A3'], 23.06, .66, .27, .1, .1, 1700); st(['G#2', 'E3', 'B3'], 23.70, .66, .30, .1, .1, 1900); st(['A2', 'E3', 'C#4', 'E4'], 24.32, .66, .34, .1, .1, 2300)
[put(tabor(.05 + .006 * j, True, j), 23.4 + .08 * j, 1.0, .15) for j in range(19)]; horns(['A3', 'C#4', 'E4', 'A4'], 24.50, .46, .36); put(cymbal(.24, 1.0), 24.50, 1.0, .2); kit(22.42, .64, 14, 'k...g...k...g...', .5, .04)
# 13-14. the plan: the tune on tiptoe
q = .35; creep(24.98, 6, q, ['E2', 'G2', 'A2'], .52, .11); tune(bassoon, tr(TM, -1) + [('A3', 4, .5), ('C4', 4.5, .5), ('B3', 5, .9)], 24.98, .30, q, -.15); [put(clav(c, .10, .16), 24.98 + q * (k + .5), 1.0, .35) for k, c in enumerate([['E4', 'G4', 'B4'], ['E4', 'G4', 'B4'], ['D4', 'G4', 'B4'], ['D4', 'G4', 'B4'], ['E4', 'A4', 'C5'], ['D#4', 'F#4', 'B4']])]; kit(24.98, q, 24, 'k...g.g.k.g.g...', .5, .045)
q = .34; creep(27.08, 4, q, ['E2', 'G2'], .50, .10); tune(clar, TN, 27.08, .24, q, .2); [put(clav(['E4', 'G4', 'B4'], .10, .15), 27.08 + q * (k + .5), 1.0, .35) for k in range(4)]; kit(27.08, q, 16, 'k...g.g.', .5, .045)
# 15. ta-da. silence. a gulp.
put(cymbal(.36, 1.8), 28.70, 1.0, .2); horns(['E3', 'B3', 'E4', 'G#4', 'B4', 'E5'], 28.70, .92, .46, 3800); put(timp(hz('E2'), .6), 28.70); st(['E2', 'B2', 'G#3', 'E4', 'B4'], 28.70, .92, .34, .03, .08, 2600); hrp(['E4', 'G#4', 'B4', 'E5', 'G#5', 'B5', 'E6'], 28.74, .05, .18); [put(tabor(.10 + .02 * j, True, j), 28.42 + .07 * j, 1.0, .1) for j in range(4)]
wah('B3', 'A#3', 29.90, .22, .24); wah('A3', 'G#3', 30.16, .22, .24); wah('G3', 'E3', 30.42, .30, .26)
# 16. the letter
eps(['E3', 'B3', 'E4', 'G4'], 30.76, 1.5, .17); put(piano(hz('E2'), 1.8, .5), 31.10); put(piano(hz('A#2'), 1.6, .34), 31.10); st(['E2', 'A#2', 'G3'], 31.10, 1.05, .30, .05, .15, 1500); tune(clar, [('B4', 0, .8), ('A4', 1, .8), ('G4', 2, 1.3)], 31.14, .20, .35, .2)
# 17. never a prize
q = 2.3 / 6; creep(32.28, 6, q, ['E2', 'C2', 'B1'], .52, .11); tune(bassoon, tr(TN, -1) + [('G3', 4, .5), ('F#3', 4.5, .5), ('E3', 5, .85)], 32.28, .32, q, -.15); [put(mar(hz(x), .26), a, 1.0, .2) for x, a in (('A#4', 32.98), ('E4', 33.12))]
# 18. so he sued
q = .34; drums(34.58, 35.92, 16, 's.ssb.s.S.ssb.rs', .20); pw('E2', 34.92, .42, .34); put(timp(hz('E2'), .6), 34.92); horns(['E3', 'B3', 'E4'], 34.92, .30, .34); pw('B1', 35.48, .40, .36); put(timp(hz('B2') / 2, .6), 35.48); horns(['D#3', 'B3', 'F#4'], 35.48, .36, .40)
# 19. the ruling: the tune as a slow hymn
sq(['C#2', 'G#2', 'E3', 'C#4'], 35.94, .92, .36, .12, .1, 1700); sq(['A1', 'E2', 'C#3', 'A3'], 36.84, .86, .36, .1, .08, 1700); put(organ(['C#3', 'G#3', 'E4'], .88, .15), 35.94); put(organ(['A2', 'E3', 'C#4'], .82, .15), 36.84); tune(horn, [('E3', 0, .5), ('B3', .5, 1), ('A3', 1.5, .5), ('C#4', 2, 1.0), ('B3', 3, .9)], 35.96, .32, .44); put(timp(hz('C#3') / 2, .4), 35.94)
q = .41; pz([('B2', 0, 1), ('F#3', .5, .7), ('D#3', 1, .8), ('F#3', 1.5, .7), ('E2', 2, 1), ('B2', 2.5, .7), ('G#2', 3, .8), ('B2', 3.5, .7)], 37.72, .46, q); [put(woodblock(.12, 900 if k % 2 else 1150), 37.72 + q * (k + .5), 1.0, .3) for k in range(4)]; tune(clar, [('F#4', 0, .5), ('D#4', .5, .5), ('F#4', 1, .5), ('D#4', 1.5, .5), ('E4', 2, .5), ('G#4', 2.5, .5), ('B4', 3, .9)], 37.72, .24, q, .2); sq(['B2', 'F#3', 'D#4'], 37.72, .8, .16, .1, .1, 1500); sq(['E2', 'B2', 'G#3'], 38.54, .8, .16, .1, .1, 1500)
# 20. evidently a joke: the swagger, very small
tv = np.zeros((2, N)); [put(gtr([hz(x), hz(x) * 1.4983], .24, .34, 5), 39.42 + .30 * k, 1.0, .3, tv) for k, x in enumerate(['E3', 'G3', 'A3', 'E3', 'D4', 'A3', 'E3'])]; music += np.stack([filt(c, 480, 2800, 2) for c in tv]) * .34
q = .425; pz([('A2', 0, 1), ('E3', .5, .7), ('C#3', 1, .8), ('E3', 1.5, .7), ('B2', 2, 1), ('F#3', 2.5, .7), ('B2', 3, .9), ('D#3', 3.5, .7)], 39.38, .44, q); eps(['A3', 'C#4', 'E4'], 39.38, .8, .12); eps(['A3', 'B3', 'D#4'], 40.23, .8, .12); wah('E4', 'D#4', 40.70, .22, .20); wah('C4', 'B3', 40.98, .34, .22)
# 21. again, up the steps; again, no
drums(41.52, 42.45, 8, 'b.s.b.ss', .26); st(['A1', 'E2', 'C3', 'A3'], 41.50, .46, .34, .05, .08, 1900); st(['B1', 'F#2', 'D#3', 'B3'], 41.96, .48, .36, .05, .06, 2100); br([('A3', 0, .9), ('C4', 1, .9), ('D#4', 2, .7)], 41.52, .32, .32, -.2); put(timp(hz('A2'), .5), 41.52)
st(['C2', 'G2', 'E3', 'C4'], 42.44, .92, .36, .05, .06, 1900); put(troll(hz('E2'), .80, .08, .9, 18), 42.52, .5); put(rev_cymbal(.8, .30), 42.60); put(boom(1.4, 1.0, 55, 30), 43.40, .34); horns(['E3', 'B3', 'E4', 'G4'], 43.40, .30, .46, 2800); pw('E2', 43.40, .40, .34); put(timp(hz('E2'), .7), 43.40)
# 22. one lonely electric piano
tune(lambda f, d, v: ep(f, max(.9, d + .7), v), [('E4', 0, .5), ('B4', .5, 1), ('A4', 1.5, .5), ('C#5', 2, 1.0), ('B4', 3, .8)], 44.14, .30, .40, .05); eps(['A2', 'E3', 'C#4'], 44.14, 1.0, .15); eps(['F#2', 'E3', 'A3'], 44.94, 1.0, .14)
# 23. the question: a held breath, then the swagger peeks back over the roof
put(pad(['B1', 'F#2', 'B2', 'E3'], 1.7, .8, .3, .3), 45.66, .24); eps(['B2', 'A3', 'C#4', 'F#4'], 45.68, 1.6, .16); [put(ep(hz(x), 1.2, .15), 46.02 + .24 * j, 1.0, .2 * (-1) ** j) for j, x in enumerate(['F#4', 'A4', 'B4', 'C#5'])]; put(rev_cymbal(.6, .22), 46.62)
q = .3625; kit(47.20, q, 16, 'k..kb.g.k.k.b.gg', .80, .05); [pw(r, 47.20 + a * q, d * q * .9, .28) for r, a, d in (('E2', 0, .7), ('E2', .75, .22), ('G2', 1, .7), ('A2', 1.75, 1.0), ('D3', 3, .45), ('B2', 3.5, .45))]; bass([('E1', 0, .5, 0), ('E2', .75, .2, 1), ('G1', 1, .6, 0), ('A1', 1.75, .8, 0), ('D2', 3, .4, 0), ('B1', 3.5, .4, 0)], 47.20, q, .42); lead(T1, 47.20, q, .24)
pw('E2', 48.65, .90, .30, False, 0.0, 2.5198); put(cymbal(.30, 1.8), 48.65, 1.0, .2); put(kick(.5), 48.65); put(sb(hz('E1'), .8, .44), 48.65); horns(['E4', 'G#4', 'B4'], 48.65, .60, .30); hrp(['E5', 'G#5', 'B5', 'E6'], 48.70, .06, .13)
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.0), (47.0, 1.0), (47.25, 1.15), (48.8, 1.15), (49.45, 0.0), (49.6, 0.0)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
OUT = [(-0.3, 2.92, 1), (4.12, 5.52, 1), (14.5, 20.4, 1), (22.4, 24.96, 1), (27.06, 28.42, 1), (41.5, 42.45, 1), (44.1, 49.4, 1)]; bed(air(70, 650), OUT, 0.0050, -0.35); bed(air(90, 1400), OUT, 0.0036, 0.35)   # open air
INS = [(2.92, 4.12, 1), (5.52, 14.5, 1), (20.4, 22.4, 1), (24.96, 27.06, 1), (28.42, 41.5, 1), (42.45, 44.1, 1)]; bed(air(60, 420), INS, 0.0050, 0.1); bed(room(DUR, 34)[:N], INS, 0.0036, -0.2)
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


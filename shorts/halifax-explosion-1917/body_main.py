# ================= THE HALIFAX EXPLOSION, 1917: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original. One harbour tune runs through it: a horn call in D minor over cold strings. The blast breaks it. It comes back as a clock,
# as a ship's slow machine, as a telegraph key; it is blown apart a second time, mourned by one fiddle, carried north by a train, danced in
# D major on the Nova Scotia road, and sung whole at last under the bells and the lights.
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

def blast(vel=1.0, seed=6, d=4.6):
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); x = 1.3 * np.sin(2 * np.pi * np.cumsum(28 + 62 * np.exp(-t * 9)) / SR) * np.exp(-t * 1.1) + filt(r.standard_normal(n), 25, 190) * 2.1 * np.exp(-t * 0.75) + 0.9 * filt(r.standard_normal(n), 190, 1500) * np.exp(-t * 2.0) + 0.6 * filt(r.standard_normal(n), 1500, 7500) * np.exp(-t * 10)
    return vel * norm(np.tanh(1.7 * norm(x))) * np.minimum(1, t / 0.003)
def rumble(d, vel=1.0, seed=7, hi=170): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); g = np.clip(0.7 + 6 * filt(r.standard_normal(n), 1, 5), 0.25, 2.2); return vel * norm(filt(r.standard_normal(n), 28, hi) * g + 0.25 * filt(r.standard_normal(n), hi, 900) * g)
def debris(d, vel=1.0, seed=8, rate=26, lo=200, hi=2600): r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n); [x.__setitem__(slice(i, i + 2600), x[i:i + 2600] + r.uniform(.2, 1) * filt(r.standard_normal(2600), lo * r.uniform(.7, 1.6), hi) * np.exp(-tt(2600) * r.uniform(60, 130))) for i in r.integers(0, n - 2700, int(rate * d))]; return vel * norm(x)
def glass(d, vel=1.0, seed=9, rate=60):   # panes going: a hard crack, then a long bright fall
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n); m0 = int(0.12 * SR); x[:m0] += 1.4 * filt(r.standard_normal(m0), 1200, 9000) * np.exp(-tt(m0) * 45)
    for _ in range(int(rate * d)):
        m = int(r.uniform(0.05, 0.28) * SR); i = int(r.random() ** 1.5 * (n - m)); u = tt(m); f = r.uniform(2100, 8200); x[i:i + m] += r.uniform(.1, .8) * (np.sin(2 * np.pi * f * u) + 0.5 * np.sin(2 * np.pi * f * 1.53 * u)) * np.exp(-u * r.uniform(18, 70)) + 0.3 * r.random() * filt(r.standard_normal(m), 3000, 11000) * np.exp(-u * 120)
    return vel * norm(x)
def shiphorn(d, vel=1.0, f=98, seed=3): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); s = sum(a * np.sin(2 * np.pi * f * k * (1 + 0.002 * np.sin(2 * np.pi * 4 * t)) * t + k) for k, a in ((1, 1), (2, .8), (3, .7), (4, .45), (5, .35), (6, .2), (1.498, .6), (2.996, .4))); return vel * norm(s + 0.12 * filt(r.standard_normal(n), 300, 3500)) * np.minimum(1, t / 0.09) * np.clip((d - t) / 0.16, 0, 1)
def whistle(d, vel=1.0, fs=(440, 554, 659, 830), seed=4): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); b = 1 - 0.05 * np.exp(-t * 16) - 0.05 * np.clip((t - d + 0.2) / 0.2, 0, 1); ph = 2 * np.pi * np.cumsum(b) / SR; return vel * norm(sum(np.sin(f * ph) + 0.3 * np.sin(2 * f * ph) for f in fs) + 0.8 * filt(r.standard_normal(n), 800, 6000)) * np.minimum(1, t / 0.05) * np.clip((d - t) / 0.12, 0, 1)
def tear(d, vel=1.0, seed=5):   # steel plates folding: slow stick-slip groans and a grind
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); x = 0.9 * filt(r.standard_normal(n), 90, 900) * np.clip(np.abs(filt(r.standard_normal(n), 8, 30)) / .1, 0, 2)
    for f0 in (143, 226, 371, 590): x += r.uniform(.4, .9) * np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.10 * np.sin(2 * np.pi * r.uniform(1.2, 3) * t + r.uniform(0, 6)))) / SR) * np.clip(filt(r.standard_normal(n), 2, 9) * 9, 0, 1.4)
    return vel * norm(np.tanh(1.5 * norm(x))) * np.minimum(1, t / 0.004) * np.exp(-t * 1.5 / d)
def fire(d, vel=1.0, seed=6): r = np.random.default_rng(seed); n = int(d * SR); g = np.clip(0.8 + 5 * filt(r.standard_normal(n), 2, 9), 0.3, 2); return vel * norm(filt(r.standard_normal(n), 60, 520) * g + 0.35 * filt(r.standard_normal(n), 520, 3500) * g + 0.5 * crackle(d, 1.0, 34, seed + 3)[:n])
def sounder(t0, t1, vol, pan=0.1, dot=1 / 17, pat='1011101000111011101110001011101'):   # a telegraph sounder, in time with the lever in the picture
    prev = 0
    for k in range(int((t1 - t0) / dot)):
        c = int(pat[k % len(pat)])
        if c != prev: fx.add(norm(filt(np.random.default_rng(k).standard_normal(900), 900, 7000) * np.exp(-tt(900) * 420) + 0.6 * np.sin(2 * np.pi * (2300 if c else 1750) * tt(900)) * np.exp(-tt(900) * 300)), t0 + k * dot, vol * (1 if c else .6), pan)
        prev = c
def chuff(vel=1.0, seed=1, d=0.24): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 90, 1700) + 0.35 * filt(r.standard_normal(n), 1700, 6000)) * np.minimum(1, t / 0.012) * np.exp(-t * 13)
def diesel(d, vel=1.0, seed=2, f=31): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); fr = f * (1 + 0.10 * np.sin(np.pi * t / d)); ph = np.cumsum(fr) / SR; s = 2 * (ph % 1) - 1; return vel * norm(filt(s, 40, 480, 2) + 0.5 * filt(r.standard_normal(n), 60, 600) * (0.6 + 0.4 * np.sin(2 * np.pi * ph * 2)))
def airhorn(d, vel=1.0): n = int(d * SR); t = tt(n); s = sum(2 * ((f * t) % 1) - 1 for f in (311, 370, 466)); return vel * norm(filt(s, 250, 2600, 2)) * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.08, 0, 1)
def cheer(d, vel=1.0, seed=8): r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n); t = tt(n); [x.__iadd__(r.uniform(.4, 1) * filt(2 * ((np.cumsum(r.uniform(190, 460) * (1 + 0.12 * np.sin(2 * np.pi * r.uniform(.5, 1.6) * t + r.uniform(0, 6)))) / SR) % 1) - 1, 500, 2700, 2) * np.clip(np.sin(2 * np.pi * r.uniform(.4, .9) * t + r.uniform(0, 6)) + .5, 0, 1)) for _ in range(16)]; return vel * norm(norm(x) + 0.35 * norm(filt(r.standard_normal(n), 700, 4000)))
def pbell(f, d=4.5, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * m * t + k) * np.exp(-t * q) for k, (m, a, q) in enumerate([(0.5, .55, .6), (1, 1, .8), (1.189, .6, 1.2), (1.5, .35, 1.6), (2, .7, 1.7), (2.52, .25, 2.6), (3.01, .25, 3.2), (4.1, .18, 5)]))) * np.minimum(1, t / 0.003)
def firebell(t0, n, dt, vol, pan=0.2): [fx.add(clink(1.0, 1) * 0 + pbell(1180 if j % 2 else 1180, 0.7, 1.0)[:len(clink(1.0, 1))], t0 + j * dt, vol, pan) for j in range(n)]
# 1. at the frosted window
fx.add(fade(wind(1.7, 1.0, 3, 430), 0.05, 0.2), 0.0, 0.036, -0.2); fx.add(shaped(squeak(1.0, 0.5, 640), [(0, 0), (.1, 1), (.5, 0)]), 0.12, 0.018, 0.2); fx.add(shaped(squeak(1.0, 0.42, 720), [(0, 0), (.1, 1), (.42, 0)]), 0.72, 0.015, -0.1); fx.add(shiphorn(0.9, 1.0, 98), 0.30, 0.030, 0.3); fx.add(fade(fire(1.6, 1.0, 4), 0.1, 0.1), 0.0, 0.018, 0.3)
fx.add(blast(1.0, 21, 2.2), 1.62, 0.055); fx.add(glass(0.5, 1.0, 22, 70), 2.03, 0.115); fx.add(slam(1.0, 6), 2.02, 0.10)
# 2. over the city
fx.add(blast(1.0, 6, 5.0), 2.33, 0.21); fx.add(shaped(rumble(2.4, 1.0, 24, 240), [(0, 1), (1.6, .8), (2.4, .3)]), 2.35, 0.110); fx.add(shaped(wind(1.9, 1.0, 25, 900), [(0, 0), (.4, 1), (1.9, .4)]), 2.45, 0.085); fx.add(fade(debris(1.7, 1.0, 26, 34), 0.1, 0.4), 2.7, 0.055)
# 3. what was left
fx.add(fade(wind(2.4, 1.0, 27, 420), 0.2, 0.3), 4.15, 0.060); fx.add(fade(fire(2.3, 1.0, 28), 0.3, 0.3), 4.2, 0.032, -0.3); fx.add(fade(debris(2.0, 1.0, 29, 5), 0.2, 0.4), 4.4, 0.022, 0.3); fx.add(pbell(hz('A3'), 2.2), 4.75, 0.022, -0.5)
# 4. the street that morning
fx.add(fade(murmur(2.6, 1.0, 5, 6), 0.2, 0.2), 6.5, 0.034); [fx.add(footstep(1.0), 6.6 + 0.34 * j, 0.016, 0.5 * (-1) ** j) for j in range(7)]; fx.add(shiphorn(1.0, 1.0, 110, 5), 7.2, 0.022, 0.5); [fx.add(gull(1.0, 0.45), a, 0.012, p) for a, p in ((6.8, -.5), (8.3, .5))]; fx.add(fade(wheels(1.4, 1.0, 14), 0.3, 0.3), 7.6, 0.020, -0.4); fx.add(bigben(hz('D4'), 2.0, 1.0), 6.6, 0.016, -0.3)
# 5. the collision
fx.add(fade(waves(1.5, 1.0, 1.8, 8), 0.1, 0.1), 9.05, 0.065); fx.add(shiphorn(0.55, 1.0, 98, 7), 9.12, 0.070, 0.3); fx.add(tear(1.4, 1.0, 5), 9.72, 0.135, 0.1); fx.add(blast(1.0, 33, 1.4), 9.72, 0.120); fx.add(fade(hiss(0.7, 1.0), 0.05, 0.3), 9.8, 0.020, 0.2); fx.add(fade(crackle(0.7, 1.0, 40, 9), 0.02, 0.3), 9.74, 0.040)
# 6. the chart
fx.add(fade(paper(1.0, 0.4), 0.02, 0.15), 10.5, 0.045); [fx.add(tap(1.0), a, 0.055, p) for a, p in ((10.76, -.2), (10.9, .2), (12.02, 0))]; fx.add(whoosh(1.3, 1.0), 10.6, 0.030); fx.add(shaped(scrape(0.6, 1.0, 7), [(0, .2), (.3, 1), (.6, 0)]), 11.2, 0.018)
# 7. Mont-Blanc
fx.add(fade(waves(1.7, 1.0, 1.9, 9), 0.15, 0.1), 12.7, 0.075); fx.add(shaped(rumble(1.7, 1.0, 36, 120), [(0, .6), (1.7, 1)]), 12.7, 0.055); [fx.add(thud(1.0, 40 + j, 62), 12.78 + 0.42 * j, 0.040) for j in range(4)]; fx.add(shiphorn(1.1, 1.0, 82, 9), 12.95, 0.045, -0.2); fx.add(gull(1.0, 0.5), 13.6, 0.012, 0.5)
# 8. the hold
fx.add(creak(0.8, 1.0, 120, 41), 14.4, 0.050, -0.3); fx.add(creak(0.9, 1.0, 95, 42), 15.5, 0.045, 0.3); fx.add(fade(rumble(2.6, 1.0, 43, 110), 0.1, 0.2), 14.35, 0.045); [fx.add(thud(1.0, 44 + j, 75), 14.45 + 0.42 * j, 0.028) for j in range(6)]; [fx.add(clink(1.0, 46 + j), a, 0.012, p) for j, (a, p) in enumerate(((14.9, .4), (15.7, -.4), (16.4, .2)))]
[fx.add(blast(1.0, 60 + j, 1.6), a, 0.016, p) for j, (a, p) in enumerate(((15.98, -.6), (16.35, .5), (16.7, -.2)))]
# 9. fire on deck
fx.add(shaped(fire(1.8, 1.0, 48), [(0, .5), (.8, .9), (1.8, 1)]), 16.98, 0.110); fx.add(whoosh(0.8, 1.0), 17.3, 0.065); fx.add(blast(1.0, 49, 1.3), 18.0, 0.060, 0.2); fx.add(fade(crowd(1.4, 1.0, 50, 0.95), 0.1, 0.2), 17.1, 0.024, -0.2); [fx.add(boot(1.0, 51 + j), 17.05 + 0.17 * j, 0.024, 0.4 * (-1) ** j) for j in range(9)]
# 10. two boats rowing for it
fx.add(fade(waves(2.0, 1.0, 1.5, 11), 0.1, 0.15), 18.7, 0.070); [fx.add(creak(0.3, 1.0, 230 + 20 * j, 52 + j), 18.85 + 0.6 * j, 0.034, 0.3 * (-1) ** j) for j in range(3)]; [fx.add(squelch(0.35, 1.0), 19.05 + 0.6 * j, 0.032, 0.3 * (-1) ** j) for j in range(3)]; fx.add(fade(crowd(1.6, 1.0, 55, 1.0), 0.1, 0.3), 18.9, 0.016); fx.add(fade(fire(2.0, 1.0, 56), 0.1, 0.2), 18.7, 0.045, 0.3)
# 11-12. people came out to look
fx.add(fade(murmur(3.6, 1.0, 58, 12), 0.2, 0.2), 20.7, 0.050); fx.add(fade(fire(3.7, 1.0, 59), 0.2, 0.2), 20.7, 0.034, 0.3); [fx.add(footstep(1.0), 20.8 + 0.29 * j, 0.018, 0.5 * (-1) ** j) for j in range(6)]; fx.add(fade(wheels(0.9, 1.0, 21), 0.2, 0.2), 21.6, 0.024, -0.3); firebell(22.55, 9, 0.19, 0.034); fx.add(fade(diesel(1.8, 1.0, 60, 26), 0.1, 0.2), 22.5, 0.040, 0.3); fx.add(shaped(hiss(1.6, 1.0), [(0, 0), (.4, 1), (1.6, .7)]), 22.8, 0.016, 0.2); fx.add(blast(1.0, 61, 1.2), 23.4, 0.045)
# 13. behind glass
fx.add(fade(murmur(1.8, 1.0, 64, 3), 0.2, 0.2), 24.45, 0.014); [fx.add(click(1.0, 0.014, 900, 3500), 24.5 + 0.5 * j, 0.026, 0.4) for j in range(4)]; fx.add(fade(fire(1.9, 1.0, 65), 0.2, 0.2), 24.4, 0.012, -0.3); [fx.add(tap(1.0), a, 0.022) for a in (25.1, 25.24)]
# 14. the key
sounder(26.6, 27.72, 0.085); [fx.add(click(1.0, 0.014, 900, 3500), 26.5 + 0.5 * j, 0.024, -0.4) for j in range(3)]; fx.add(fade(fire(1.3, 1.0, 66), 0.1, 0.1), 26.35, 0.018, 0.3)
# 15. 9:04:35
fx.add(fade(waves(0.6, 1.0, 1.5, 12), 0.05, 0.05), 27.68, 0.040); fx.add(gull(1.0, 0.4), 27.8, 0.016, -0.4)
fx.add(blast(1.0, 70, 5.4), 28.20, 0.30); fx.add(blast(1.0, 71, 4.0), 28.62, 0.17, -0.2); fx.add(shaped(rumble(6.0, 1.0, 72, 260), [(0, 1), (2.6, .9), (4.4, .4), (6, .1)]), 28.2, 0.140); fx.add(shaped(wind(1.4, 1.0, 73, 1100), [(0, 0), (.25, 1), (1.4, .3)]), 28.55, 0.10)
# 16. the wave
fx.add(shaped(waves(1.6, 1.0, 3.2, 13, 5200), [(0, .5), (.8, 1), (1.6, .8)]), 29.3, 0.16); fx.add(shaped(hiss(1.5, 1.0), [(0, .3), (.9, 1), (1.5, .3)]), 29.35, 0.050); [fx.add(creak(0.5, 1.0, 110 + 30 * j, 74 + j), 29.5 + 0.4 * j, 0.045, 0.4 * (-1) ** j) for j in range(3)]; fx.add(shiphorn(0.5, 1.0, 180, 11), 29.75, 0.022, -0.4)
# 17. the street comes down
for j in range(6): fx.add(slam(1.0, 80 + j), 30.72 + 0.17 * j, 0.090, 0.5 * (-1) ** j); fx.add(tear(0.7, 1.0, 90 + j), 30.75 + 0.18 * j, 0.040, -0.5 * (-1) ** j)
fx.add(shaped(debris(1.9, 1.0, 91, 70), [(0, .4), (.4, 1), (1.9, .3)]), 30.7, 0.12); fx.add(shaped(rumble(1.6, 1.0, 92, 320), [(0, .8), (.5, 1), (1.6, .3)]), 30.7, 0.10)
# 18. glass
fx.add(glass(1.7, 1.0, 95, 120), 32.42, 0.150, -0.2); fx.add(glass(1.4, 1.0, 96, 110), 32.62, 0.130, 0.35); fx.add(shaped(wind(1.0, 1.0, 97, 900), [(0, 0), (.2, 1), (1, .1)]), 32.4, 0.060); fx.add(fade(crowd(1.3, 1.0, 98, 1.12), 0.05, 0.4), 32.55, 0.052)
# 19-21. after
fx.add(fade(wind(6.4, 1.0, 100, 380), 0.4, 0.4), 33.9, 0.060); fx.add(fade(fire(2.6, 1.0, 101), 0.3, 0.4), 33.9, 0.042, -0.3); fx.add(fade(debris(2.3, 1.0, 102, 5), 0.2, 0.4), 34.0, 0.022, 0.4); fx.add(creak(0.8, 1.0, 140, 103), 35.0, 0.018, 0.4); fx.add(click(1.0, 0.02, 700, 3000), 34.2, 0.030)
fx.add(fade(paper(1.0, 0.45), 0.02, 0.15), 36.52, 0.060); fx.add(paper(1.0, 0.25), 37.4, 0.022); [fx.add(pbell(hz('D3'), 3.4), a, 0.036, -0.2) for a in (36.6, 38.5)]
[fx.add(crunch(1.0), 38.6 + 0.42 * j, 0.022, 0.5 * (-1) ** j) for j in range(4)]; [fx.add(scrape(0.3, 1.0, 105 + j), 38.8 + 0.6 * j, 0.022, -0.3) for j in range(2)]; fx.add(fade(murmur(1.6, 1.0, 106, 3), 0.2, 0.2), 38.6, 0.014)
# 22. Boston
fx.add(fade(murmur(7.4, 1.0, 110, 12), 0.3, 0.2), 40.3, 0.030); fx.add(shaped(hiss(1.6, 1.0), [(0, 0), (.3, 1), (1.6, .1)]), 40.35, 0.030, 0.4); fx.add(pbell(880, 0.9), 40.9, 0.014, -0.4); fx.add(whistle(0.6, 1.0), 41.5, 0.014, 0.4)
# 23. the wire
sounder(42.25, 43.3, 0.050, -0.4, 1 / 15); fx.add(fade(paper(1.0, 0.35), 0.02, 0.1), 42.22, 0.055); fx.add(click(1.0, 0.014, 900, 3500), 43.0, 0.020); fx.add(click(1.0, 0.014, 900, 3500), 43.5, 0.020)
# 24-25. crates and bags
[fx.add(thud(1.0, 112 + j, 110), a, 0.055, p) for j, (a, p) in enumerate(((44.5, .3), (45.1, .3), (45.7, .3)))]; [fx.add(boot(1.0, 116 + j), 44.2 + 0.27 * j, 0.024, 0.4 * (-1) ** j) for j in range(7)]; fx.add(shaped(hiss(1.6, 1.0), [(0, 0), (.4, 1), (1.6, .3)]), 44.4, 0.020, 0.4); [fx.add(boot(1.0, 130 + j), 46.22 + 0.13 * j, 0.024, 0.5 * (-1) ** j) for j in range(10)]; fx.add(whistle(0.9, 1.0, (392, 494, 587, 740)), 46.7, 0.030, 0.4); fx.add(pbell(700, 1.0), 46.35, 0.016, 0.4)
# 26. the relief train
for j in range(13): fx.add(chuff(1.0, 140 + j), 47.55 + 0.145 * j, 0.085 * (1 if j % 4 == 0 else .72), 0.1)
fx.add(whistle(0.85, 1.0, (370, 466, 554, 698)), 47.75, 0.060, 0.1); fx.add(fade(rumble(1.9, 1.0, 150, 200), 0.05, 0.15), 47.52, 0.070); fx.add(shaped(wind(2.0, 1.0, 151, 760), [(0, .4), (1, 1), (2, .5)]), 47.5, 0.090); fx.add(fade(hiss(1.8, 1.0), 0.05, 0.2), 47.55, 0.028); [fx.add(clink(1.0, 160 + j), 47.6 + 0.29 * j, 0.014, 0.3) for j in range(6)]
# 27. the road today
fx.add(shaped(diesel(2.5, 1.0, 152, 33), [(0, .3), (1.8, 1), (2.5, .9)]), 49.42, 0.080, -0.2); fx.add(airhorn(0.28, 1.0), 50.42, 0.030, -0.2); fx.add(airhorn(0.45, 1.0), 50.78, 0.030, -0.2); fx.add(fade(cheer(2.4, 1.0, 153), 0.2, 0.2), 49.5, 0.046, 0.2); fx.add(fade(claps(2.3, 1.0, 5, 40), 0.2, 0.2), 49.55, 0.030, 0.3); [fx.add(gull(1.0, 0.45), a, 0.012, p) for a, p in ((49.8, -.5), (51.2, .4))]
# 28. lights on
fx.add(slam(1.0, 7), 52.10, 0.050); fx.add(fade(cheer(2.5, 1.0, 155), 0.06, 0.5), 52.14, 0.075); fx.add(fade(claps(2.3, 1.0, 9, 80), 0.1, 0.5), 52.25, 0.045); fx.add(fade(murmur(1.0, 1.0, 156, 14), 0.1, 0.4), 51.88, 0.035)
# 29. the bells on the hill
[fx.add(pbell(hz(q), 4.0), a, g, p) for a, q, g, p in ((54.62, 'D3', .060, -.1), (55.35, 'A3', .034, .2), (56.0, 'F#3', .034, -.2), (56.62, 'E3', .034, .1), (57.2, 'D3', .044, 0))]; fx.add(fade(wind(2.9, 1.0, 160, 400), 0.2, 0.2), 54.6, 0.034); [fx.add(gull(1.0, 0.45), a, 0.012, p) for a, p in ((54.9, -.4), (56.9, .5))]
# 30. the blanket
fx.add(fade(rustle(1.0, 1.0, 60, 600, 3800, 12), 0.05, 0.3), 57.6, 0.040); fx.add(fade(wind(1.6, 1.0, 161, 380), 0.2, 0.2), 57.5, 0.045); fx.add(crunch(1.0), 58.1, 0.012, 0.3); fx.add(fade(murmur(1.4, 1.0, 162, 3), 0.2, 0.2), 57.6, 0.012)
# 31. every winter
fx.add(fade(murmur(4.2, 1.0, 163, 10), 0.3, 1.2), 59.05, 0.024); fx.add(clink(1.0, 9), 60.1, 0.024, 0.3); fx.add(jingle(1.0, 5), 60.12, 0.020, 0.3); [fx.add(jingle(1.0, 170 + j), 60.9 + 0.36 * j, 0.010, 0.4) for j in range(5)]; fx.add(fade(cheer(1.9, 1.0, 164), 0.3, 0.9), 60.9, 0.026)
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.0), (1.6, 1.0), (2.3, .62), (3.8, .62), (4.4, 1.0), (28.15, 1.0), (28.2, .80), (28.34, .42), (30.2, .52), (30.7, .62), (33.6, .72), (34.2, 1.1), (47.4, 1.1), (47.6, .8), (49.3, .8), (49.6, 1.0), (63.4, 1.0)]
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
# the harbour tune: D A G F E D (minor), and D A G F# E D, up to B and home, in the major
# 1. the window: the tune frozen, a held breath
put(tremolo(['D5', 'F5', 'A5'], 1.6, 0.085, 7, 5200, 0.05, 0.05), 0.0); st(['D2', 'A2', 'F3'], 0.0, 1.55, 0.24, 0.05, 0.08, 1100); cel([('D5', 0, 1), ('A5', 1, 1), ('G5', 2, .9), ('F5', 3, .9)], 0.05, 0.30, 0.36); [put(timp(hz('D2'), 0.22 + 0.10 * j), 0.05 + 0.40 * j) for j in range(4)]; put(riser(1.55, 0.13, 300, 5200), 0.05)
# 2. the blast over the city: everything at once
put(boom(3.6, 0.80, 50, 25), 2.34); put(cymbal(0.26, 2.6), 2.34); put(brass(['D2', 'A2', 'D3', 'F3', 'A3', 'D#4'], 1.7, 0.52, 0.02, 0.4, 2700), 2.34); [put(timp(hz(q), v), a) for a, q, v in ((2.34, 'D2', .75), (2.72, 'D2', .4), (2.9, 'D2', .5), (3.08, 'A2', .5), (3.46, 'D2', .55), (3.84, 'D2', .5), (4.0, 'D#2', .55))]
low(['D3', 'A3', 'D4', 'F4'], 2.4, 1.6, 0.26, 'a', 0.08, 0.4); ost(2.72, 4.2, ['D2', 'D2', 'D#2'], 0.19, 0.34, 0.3, (0, 0, 12, 1), 1900); hn([('D4', 0, 1), ('A4', 1, 1), ('G4', 2, .8), ('F4', 2.8, 1.8)], 2.50, 0.32, 0.38)
# 3. the empty city
st(['A#2', 'F3', 'D4', 'A4'], 4.2, 1.1, 0.27, 0.1, 0.3, 1800); st(['A2', 'E3', 'C#4', 'G4'], 5.3, 1.1, 0.26, 0.1, 0.3, 1700); fd([('D5', 0, 1), ('F5', 1, .5), ('E5', 1.5, 1.1), ('C#5', 2.7, 1.0), ('D5', 3.7, 1.0)], 4.35, 0.10, 0.44); low(['D3', 'F3'], 4.3, 1.9, 0.12, 'o', 0.3, 0.5)
# 4. that morning: a clock for pizzicato and piano
C = 0.325; [put(pizz(hz(q), 0.30), 6.52 + C * j, 1.0, 0.1 * (-1) ** j) for j, q in enumerate(['D3', 'A3', 'F3', 'A3', 'A#2', 'F3', 'D3', 'F3'])]; pn([('D4', 0, .9), ('A4', 2, .9), ('G4', 3, .7), ('F4', 4, .8), ('E4', 5, .6), ('D4', 6, .8), ('C4', 7, .6)], 6.52, 0.24, C, 0.15); st(['D3', 'A3'], 6.5, 1.25, 0.14, 0.3, 0.3, 1200); st(['A#2', 'F3'], 7.8, 1.25, 0.15, 0.3, 0.2, 1200); [put(woodblock(0.09 * (1 if j % 2 else .7), 1100 if j % 2 else 860), 6.52 + C * j, 1.0, 0.35) for j in range(8)]
# 5. two ships
ost(9.1, 9.72, ['D2', 'D#2'], 0.103, 0.36, 0.5, (0, 0, 12, 1), 1900); put(riser(0.62, 0.12, 300, 4200), 9.1); put(brass(['D2', 'A2', 'D#3', 'G#3', 'C4'], 0.75, 0.50, 0.015, 0.4, 2600), 9.72); put(timp(hz('D2'), 0.65), 9.72); put(cymbal(0.13, 1.6), 9.72); put(tremolo(['D4', 'D#4', 'A4'], 0.75, 0.16, 12, 2600, 0.1, 0.1), 9.75)
# 6. on the chart
for j in range(12): put(harp(hz(['G2', 'D3', 'A#3', 'D4', 'G4', 'A#4', 'A4', 'E4', 'C#4', 'A3', 'E3', 'A2'][j]), 1.4, 0.21), 10.52 + 0.172 * j, 1.0, -0.45 + 0.08 * j)
st(['G2', 'D3', 'A#3'], 10.5, 1.1, 0.22, 0.12, 0.2, 1500); st(['A2', 'E3', 'C#4'], 11.6, 1.1, 0.23, 0.10, 0.2, 1500); hn([('D4', 0, 1), ('G4', 1, 1), ('F4', 2, 1), ('E4', 3, 1.8)], 10.7, 0.15, 0.44)
# 7-8. what she carried: a slow machine, a half step that will not settle
put(brass(['D2', 'A2', 'D3'], 0.9, 0.34, 0.08, 0.3, 1300), 12.72); put(brass(['D#2', 'A#2', 'D#3'], 0.75, 0.36, 0.06, 0.3, 1400), 13.56); [put(timp(hz('D2'), 0.34 if j % 2 == 0 else 0.20), 12.72 + 0.42 * j) for j in range(10)]; low(['D3', 'A3'], 12.8, 1.4, 0.13, 'o', 0.2, 0.3)
ost(14.35, 16.98, ['D2', 'D2', 'D#2', 'D2', 'E2', 'F2'], 0.21, 0.26, 0.5, (0, 0, 1, 0), 1300); put(tremolo(['A4', 'A#4', 'D5'], 2.5, 0.17, 11, 2900, 0.5, 0.1), 14.4); [put(field(0.20 * (1 if j % 4 == 0 else .5) * (0.7 + 0.05 * j)), 15.60 + 0.105 * j) for j in range(13)]; hn([('D4', 0, 1), ('D#4', 1, 1), ('A4', 2, 1.4), ('G#4', 3.4, 2)], 14.6, 0.20, 0.42); put(swell_cym(1.0, 0.10), 16.0)
# 9-10. fire, and the boats
ost(17.0, 18.7, ['D2', 'F2', 'G2', 'G#2'], 0.142, 0.33, 0.35, (0, 12, 7, 12), 1800); [put(timp(hz(q), v), a) for a, q, v in ((17.0, 'D2', .5), (17.57, 'D2', .35), (17.85, 'D2', .4), (18.14, 'G2', .5), (18.42, 'G#2', .5))]; st(['D3', 'A3', 'F4'], 17.0, 0.8, 0.26, 0.05, 0.2, 2200); st(['G3', 'A#3', 'E4'], 17.85, 0.85, 0.28, 0.05, 0.2, 2300)
hn([('D4', 0, .9), ('A4', 1, .9), ('G4', 2, .9), ('F4', 3, .9), ('E4', 4, 1.2)], 18.72, 0.27, 0.36); ost(18.7, 20.68, ['D2', 'C2', 'A#1', 'A1'], 0.165, 0.30, 0.0, (0, 7, 12, 7), 1700); [put(frame(0.28 * (1 if j % 2 == 0 else .55), j), 18.7 + 0.33 * j) for j in range(6)]; st(['D3', 'F3', 'A3'], 18.7, 0.95, 0.21, 0.1, 0.2, 1900); st(['A#2', 'F3', 'D4'], 19.7, 0.95, 0.22, 0.1, 0.2, 1900)
# 11-12. people came out to look: the tune nearly cheerful over a bass that is not
cel([('D5', 0, .8), ('A5', 1, .8), ('G5', 2, .8), ('F#5', 3, .8), ('E5', 4, .7), ('D5', 5, .8)], 20.78, 0.24, 0.30, 0.3); st(['D3', 'A3', 'F#4'], 20.72, 1.6, 0.17, 0.2, 0.3, 1600); put(pad(['D2', 'G#2'], 1.9, 0.20, 0.6, 0.3), 20.9)
ost(22.5, 24.38, ['D2', 'D#2', 'E2', 'F2'], 0.188, 0.27, 0.4, (0, 0, 12, 0), 1500); st(['D3', 'G#3', 'B3'], 22.5, 1.7, 0.20, 0.3, 0.2, 1700); put(swell_cym(1.2, 0.09), 23.2); put(timp(hz('D2'), 0.4), 22.52); put(timp(hz('F2'), 0.4), 23.95)
# 13. the family: almost nothing
pn([('D5', 0, .8), ('A5', 1, .7), ('G5', 2, .7), ('F5', 3, .8), ('E5', 4.1, .6)], 24.48, 0.22, 0.36, 0.2); put(tremolo(['D3', 'D#3'], 1.8, 0.14, 8, 900, 0.4, 0.2), 24.45); [put(timp(hz('D2'), 0.15 + 0.04 * j), 24.5 + 0.5 * j) for j in range(4)]
# 14. the key, and the air going out of the room
for j in range(8): put(pizz(hz(['D3', 'D3', 'D#3', 'D3', 'F3', 'E3', 'D#3', 'D3'][j]), 0.28 + 0.02 * j), 26.4 + 0.165 * j, 1.0, 0.1 * (-1) ** j)
put(tremolo(['A4', 'D#5', 'A5'], 1.35, 0.19, 13, 4200, 0.7, 0.03), 26.38); put(riser(1.75, 0.17, 250, 6500), 26.42); st(['D2', 'A2'], 26.4, 1.7, 0.24, 0.6, 0.03, 900)
# 15. nothing, and then all of it
put(boom(4.4, 0.95, 48, 23), 28.22); put(cymbal(0.32, 3.2), 28.22); put(brass(['D1', 'D2', 'A2', 'D3', 'G#3', 'D4'], 1.15, 0.60, 0.015, 0.4, 2900), 28.22); put(field(0.5), 28.22); [put(timp(hz(q), v), a) for a, q, v in ((28.22, 'D2', .9), (28.62, 'D2', .5), (28.8, 'D2', .55), (28.98, 'D2', .6), (29.16, 'D#2', .65))]; low(['D3', 'A3', 'D4', 'A4'], 28.3, 1.1, 0.30, 'a', 0.05, 0.4); put(tremolo(['D5', 'D#5', 'A5'], 1.1, 0.17, 13, 4600, 0.05, 0.2), 28.3)
# 16-17. the wave, the houses
put(riser(1.2, 0.14, 200, 4200), 29.4); put(brass(['A#1', 'F2', 'A#2', 'D3', 'F3', 'A3'], 1.2, 0.50, 0.05, 0.3, 2600), 29.38); st(['A#2', 'F3', 'D4', 'A4'], 29.38, 1.25, 0.34, 0.05, 0.2, 2600); hn([('D4', 0, 1), ('A4', 1, 1), ('A#4', 2, 1.6)], 29.42, 0.36, 0.36); [put(timp(hz('A#1') * 2, 0.4 + 0.04 * j), 29.38 + 0.165 * j) for j in range(8)]
put(boom(2.4, 0.62, 52, 27), 30.72); put(brass(['A1', 'A2', 'E3', 'G3', 'C#4'], 0.95, 0.52, 0.02, 0.3, 2600), 30.72); ost(30.72, 32.0, ['A1', 'A1', 'A#1', 'C2'], 0.16, 0.40, 0.2, (0, 0, 12, 1), 1900); [put(field(0.42 * (1 if j % 4 == 0 else .55)), 30.72 + 0.16 * j) for j in range(8)]; hn([('E4', 0, 1), ('G4', 1, 1), ('A#4', 2, 1.4)], 30.76, 0.34, 0.36); put(cymbal(0.18, 2.0), 30.72)
# 18. glass: the top goes, and falls
for j in range(26): put(celesta(hz(['D7', 'A6', 'G#6', 'F6', 'D#6', 'D6', 'A5'][j % 7]), 0.9, 0.12 * (0.7 + 0.3 * hsh(j, 2)) * (1 - j / 40)), 32.44 + 0.055 * j, 1.0, 0.8 * np.sin(j * 1.3))
put(tremolo(['D5', 'G#5', 'D6'], 1.3, 0.20, 14, 5200, 0.03, 0.4), 32.42); st(['D2', 'A2', 'G#3'], 32.0, 1.7, 0.30, 0.2, 0.3, 1500); put(timp(hz('D2'), 0.55), 32.42); put(riser(0.42, 0.12, 900, 7000), 32.0)
# 19-21. one fiddle for the city, then the bell
st(['D2', 'A2', 'F3'], 33.92, 1.35, 0.20, 0.4, 0.4, 1000); st(['A#2', 'F3', 'D4'], 35.25, 1.3, 0.20, 0.3, 0.4, 1100); fd([('D5', 0, 1.0), ('A5', 1, 1.5), ('G5', 2.5, .5), ('F5', 3, 1.0), ('E5', 4, .7), ('D5', 4.7, 1.3)], 34.0, 0.105, 0.42)
pn([('G2', 0, .9), ('D4', 0, .7), ('A#4', 1, .8), ('A4', 2, .7), ('G4', 3, .7), ('A2', 4, .8), ('E4', 4, .7), ('C#5', 5, .7)], 36.55, 0.27, 0.40); st(['G2', 'D3', 'A#3'], 36.5, 1.0, 0.17, 0.3, 0.3, 1200); st(['A2', 'E3', 'C#4'], 37.55, 0.95, 0.18, 0.2, 0.3, 1200)
low(['D3', 'F3', 'A3'], 38.55, 1.5, 0.17, 'o', 0.3, 0.4); st(['D2', 'A2', 'F3', 'D4'], 38.5, 1.7, 0.20, 0.3, 0.4, 1100); fd([('F5', 0, 1.2), ('E5', 1.2, .8), ('D5', 2, 1.8)], 38.62, 0.085, 0.44, -0.2)
# 22. but: the first warm chord
pn([('A#2', 0, .9), ('F4', 0, .7), ('A#4', .5, .6), ('D5', 1, .8), ('C5', 2, .7), ('F2', 2.6, .8), ('A4', 2.6, .8), ('C5', 3.4, .6), ('F5', 4, .8)], 40.38, 0.29, 0.44); st(['A#2', 'F3', 'D4'], 40.35, 1.1, 0.19, 0.3, 0.3, 1600); st(['F2', 'C3', 'A3', 'F4'], 41.45, 0.85, 0.22, 0.2, 0.3, 1800)
# 23. the wire: a pulse on one note that turns into an engine
for j in range(13): put(pizz(hz(['C4', 'C4', 'G3', 'C4', 'C4', 'E4', 'C4', 'C4', 'G3', 'C4', 'E4', 'G4', 'E4'][j]), 0.24), 42.24 + 0.15 * j, 1.0, 0.25 * (-1) ** j)
st(['C3', 'G3', 'E4'], 42.2, 0.95, 0.20, 0.1, 0.2, 1700); st(['A2', 'E3', 'C#4', 'G4'], 43.18, 0.95, 0.24, 0.1, 0.2, 2000); hn([('E4', 0, 1), ('G4', 1, 1), ('A4', 2, 1.6)], 42.5, 0.17, 0.46); put(swell_cym(0.8, 0.09), 43.3)
# 24-26. the train: the tune in the horns, D major, on a motor of strings
K = 0.145; ost(44.15, 47.55, ['D2', 'D2', 'G2', 'A2', 'B2', 'G2', 'A2', 'A2'], K, 0.27, 0.5, (0, 12, 7, 12), 1700); hn([('D4', 0, 1), ('A4', 1, 1), ('G4', 2, .7), ('F#4', 2.7, .8), ('E4', 3.5, .5), ('F#4', 4, 1), ('G4', 5, .5), ('A4', 5.5, 2.1)], 44.2, 0.27, 0.43); [put(tabor(0.20 * (1 if j % 2 == 0 else .6), j % 2 == 1, j), 44.15 + 2 * K * j) for j in range(12)]
for a, d, c in ((44.15, .85, ['D3', 'A3', 'F#4']), (45.0, .85, ['G3', 'B3', 'D4']), (45.85, .85, ['B2', 'F#3', 'D4']), (46.7, .85, ['A2', 'E3', 'C#4', 'A4'])): st(c, a, d, 0.24, 0.06, 0.15, 2200)
put(boom(1.8, 0.45, 55, 32), 47.56); ost(47.55, 49.4, ['D2', 'C2', 'A#1', 'A1'], K / 1, 0.38, 0.1, (0, 0, 12, 7), 2000); hn([('D4', 0, 1), ('A4', 1, 1), ('C5', 2, 1), ('A#4', 3, .6), ('A4', 3.6, .9)], 47.6, 0.33, 0.40); st(['D3', 'A3', 'F4', 'D5'], 47.55, 0.9, 0.30, 0.04, 0.2, 2500); st(['A#2', 'F3', 'D4', 'A#4'], 48.45, 0.5, 0.30, 0.04, 0.1, 2500); st(['A2', 'E3', 'C#4', 'A4'], 48.95, 0.45, 0.31, 0.04, 0.1, 2600); [put(field(0.26 * (1 if j % 4 == 0 else .55)), 47.55 + K * j) for j in range(12)]; put(swell_cym(0.9, 0.12), 48.5)
# 27. today: a kitchen-party fiddle
R = 0.156; fd([('D5', 0, .9), ('F#5', 1, .9), ('A5', 2, .9), ('F#5', 3, .9), ('G5', 4, .9), ('F#5', 5, .9), ('E5', 6, 1.8), ('F#5', 8, .9), ('A5', 9, .9), ('B5', 10, .9), ('A5', 11, .9), ('F#5', 12, .9), ('E5', 13, .9), ('D5', 14, 2)], 49.42, 0.135, R, 0.2); [put(pizz(hz(q), 0.34), 49.42 + 2 * R * j) for j, q in enumerate(['D3', 'A3', 'G2', 'D3', 'D3', 'A3', 'A2', 'D3'])]; [put(tabor(0.24 * (1 if j % 4 == 0 else .5), j % 4 == 2, j), 49.42 + R * j) for j in range(16)]
[put(harp(hz(q), 1.0, 0.17), 49.42 + 2 * R * j, 1.0, -0.4) for j, q in enumerate(['F#4', 'A4', 'B4', 'G4', 'F#4', 'A4', 'C#5', 'D5'])]; st(['D3', 'A3', 'F#4'], 49.42, 1.2, 0.19, 0.08, 0.2, 1900); st(['A2', 'E3', 'C#4', 'G4'], 50.7, 1.15, 0.21, 0.08, 0.2, 2100); put(swell_cym(0.8, 0.09), 51.3)
# 28. the lights
put(boom(2.0, 0.34, 55, 34), 52.1); put(cymbal(0.09, 2.4), 52.1); [put(glock(hz(q), 1.6, 0.14), 52.1 + 0.075 * j, 1.0, 0.6 * np.sin(j)) for j, q in enumerate(['D5', 'F#5', 'A5', 'D6', 'F#6', 'A6', 'D7'])]; st(['A2', 'E3', 'G3', 'C#4'], 51.88, 0.22, 0.17, 0.03, 0.05, 1500)
st(['D2', 'A2', 'D3', 'F#3', 'A3', 'D4', 'F#4'], 52.1, 1.2, 0.36, 0.04, 0.3, 2600); st(['G2', 'D3', 'B3', 'G4'], 53.3, 0.65, 0.31, 0.06, 0.2, 2400); st(['A2', 'E3', 'C#4', 'A4'], 53.95, 0.65, 0.28, 0.06, 0.3, 2200); low(['D4', 'F#4', 'A4'], 52.12, 1.1, 0.24, 'a', 0.08, 0.3); low(['D4', 'G4', 'B4'], 53.3, 1.1, 0.19, 'a', 0.1, 0.4); hn([('D4', 0, 1), ('A4', 1, 1), ('G4', 2, .8), ('F#4', 2.8, .8), ('A4', 3.6, 1.6)], 52.14, 0.26, 0.44)
# 29. under the bells
pn([('B2', 0, .9), ('F#4', 0, .7), ('D4', 1, .5), ('B4', 2, .7), ('A4', 3, .6), ('G2', 4, .8), ('G4', 4, .7), ('B4', 5, .6), ('E4', 6, .6)], 54.72, 0.25, 0.40, 0.1); put(pad(['B2', 'F#3', 'D4'], 1.7, 0.20, 0.4, 0.4), 54.65); put(pad(['G2', 'D3', 'B3'], 1.3, 0.19, 0.3, 0.4), 56.25)
# 30. the blanket
st(['E3', 'G3', 'B3', 'D4'], 57.55, 0.72, 0.22, 0.2, 0.2, 1700); st(['A2', 'E3', 'G3', 'C#4'], 58.27, 0.78, 0.24, 0.15, 0.2, 1800); pn([('B4', 0, .8), ('D5', 1, .8), ('C#5', 2, .8), ('E5', 3, .8)], 57.62, 0.24, 0.37, 0.1)
# 31. the whole tune, and home
put(boom(2.6, 0.32, 52, 30), 59.07); [put(harp(hz(q), 1.8, 0.21), 59.07 + 0.105 * j, 1.0, -0.4 + 0.07 * j) for j, q in enumerate(['D3', 'A3', 'D4', 'F#4', 'A4', 'D5', 'F#5', 'A5', 'G5', 'D5', 'B4', 'G4'])]
for a, d, c in ((59.07, .9, ['D2', 'A2', 'F#3', 'D4']), (59.95, .8, ['G2', 'D3', 'B3', 'G4']), (60.72, .62, ['A2', 'E3', 'C#4', 'A4']), (61.32, 1.9, ['D2', 'A2', 'D3', 'F#3', 'A3', 'D4'])): st(c, a, d, 0.30 if a < 61 else 0.36, 0.08, 0.3 if a < 61 else 0.7, 2200)
hn([('D4', 0, 1), ('A4', 1, 1), ('G4', 2, .8), ('F#4', 2.8, .8), ('E4', 3.6, .8), ('F#4', 4.4, .6), ('D4', 5.1, 3)], 59.1, 0.25, 0.44); cel([('D6', 0, .9), ('A5', 1, .8), ('F#5', 2, .8), ('D5', 3, .9)], 61.36, 0.22, 0.34, 0.3); low(['D3', 'F#3', 'A3', 'D4'], 61.34, 1.6, 0.19, 'a', 0.15, 0.7); put(pbell(hz('D4'), 2.6, 0.10), 61.34); put(timp(hz('D2'), 0.42), 61.32); put(swell_cym(0.6, 0.06), 60.72)
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.05), (2.3, .85), (4.1, .9), (4.5, 1.7), (6.3, 1.7), (6.6, 1.0), (28.0, 1.0), (28.2, .80), (32.6, .9), (33.2, 1.4), (34.0, 2.2), (36.2, 2.2), (36.6, 1.15), (44.0, 1.05), (60.5, 1.0), (60.8, 1.15), (63.4, 1.15)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
OUT = [(2.3, 10.5, 1), (12.6, 14.4, 1), (17.0, 24.4, 1), (27.7, 40.3, 1), (47.5, 63.4, .9)]; bed(air(70, 650), OUT, 0.0060, -0.35); bed(air(90, 1400), OUT, 0.0042, 0.35)   # open air
SEA = [(0, 2.3, .5), (9.0, 10.5, 1), (12.6, 14.4, 1), (18.6, 22.6, .8), (27.6, 28.2, 1), (54.6, 57.6, .4)]; bed(air(200, 1900), SEA, 0.0050, 0.2)
DARK = [(2.3, 6.5, .7), (28.2, 34.0, 1)]; bed(air(35, 180), DARK, 0.0110, 0.0); bed(air(180, 700), DARK, 0.0030, -0.2)
INS = [(-0.3, 1.62, 1), (14.3, 17.0, 1), (24.4, 27.7, 1), (40.2, 47.6, 1)]; bed(air(60, 420), INS, 0.0050, 0.1); MAPB = [(10.45, 12.7, 1)]; bed(air(60, 300), MAPB, 0.0050, 0.0)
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


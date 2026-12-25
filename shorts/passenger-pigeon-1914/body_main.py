# ================= THE BIRDS THAT HID THE SUN: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original. Piano, a country fiddle, horns and strings share one five-note rising figure, the flight. It gathers while the sun
# goes out, plays as a street tune in Columbus, darkens, opens to its widest over the billions, is broken up by the drums of the hunt, loses
# its notes one at a time as the flocks go, is left to a lone piano at the zoo, and comes back once, slower, over an empty sky.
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

def roar(d, vel=1.0, seed=5):   # a million wings: a low gale with a fast, uneven beat in it
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); g = 1 + 0.5 * filt(r.standard_normal(n), 5, 14) / 0.02 * 0.6; x = filt(r.standard_normal(n), 70, 420) * 1.2 + filt(r.standard_normal(n), 400, 1700) * 0.55 * np.clip(g, 0.2, 2.2) + 0.16 * filt(r.standard_normal(n), 1700, 5200) * np.clip(g, 0, 2); return vel * norm(x) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.6 * t + seed))
def flaps(k=6, f=8.5, vel=1.0, seed=3, lo=250, hi=2600):   # one bird's wings: k beats
    r = np.random.default_rng(seed); n = int((k / f + 0.1) * SR); t = tt(n); e = np.zeros(n)
    for j in range(k): a = j / f * r.uniform(0.97, 1.03); e += np.where(t > a, np.minimum(1, (t - a) / 0.006) * np.exp(-(t - a) * 42), 0) * (1 - 0.35 * j / k)
    return vel * norm(filt(r.standard_normal(n), lo, hi) * e)
def flurry(d, vel=1.0, seed=3, rate=14, up=0.0):   # many birds close by, one after another
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n)
    for _ in range(int(rate * d)): y = flaps(int(r.integers(3, 8)), r.uniform(6.5, 10), r.uniform(0.25, 1), int(r.integers(1, 9999)), r.uniform(180, 420), r.uniform(1600, 4200)); i = int(max(0, r.random() ** (1 + up)) * max(1, n - len(y))); m = min(len(y), n - i); x[i:i + m] += y[:m]
    return vel * norm(x)
def keck(vel=1.0, seed=1, k=3, f=980):   # a short, hard chattering call
    r = np.random.default_rng(seed); n = int((0.11 * k + 0.08) * SR); x = np.zeros(n)
    for j in range(k): m = int(0.075 * SR); u = tt(m) / 0.075; fr = f * r.uniform(0.94, 1.06) * (1 + 0.22 * np.sin(np.pi * u)); ph = np.cumsum(fr) / SR; s = 2 * (ph % 1) - 1; i = int(j * 0.11 * SR); x[i:i + m] += filt(s, 800, 3600, 2) * np.sin(np.pi * u) ** 0.7 * r.uniform(0.6, 1)
    return vel * norm(x)
def coo(vel=1.0, f=430, d=0.55):   # one soft low note
    n = int(d * SR); t = tt(n); u = t / d; fr = f * (1 + 0.10 * np.sin(np.pi * u)) * (1 + 0.012 * np.sin(2 * np.pi * 22 * t)); ph = 2 * np.pi * np.cumsum(fr) / SR; return vel * norm(np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)) * np.sin(np.pi * u) ** 1.2
def chatter(d, vel=1.0, seed=4, rate=12):
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n)
    for _ in range(int(rate * d)): y = keck(r.uniform(0.2, 1), int(r.integers(1, 9999)), int(r.integers(1, 5)), r.uniform(760, 1350)); i = int(r.random() * max(1, n - len(y))); m = min(len(y), n - i); x[i:i + m] += y[:m]
    return vel * norm(x)
def gun(vel=1.0, seed=2):   # a black-powder shotgun outdoors: a flat crack, a heavy push, the woods answering
    r = np.random.default_rng(seed); n = int(1.5 * SR); t = tt(n); x = filt(r.standard_normal(n), 120, 6000) * np.exp(-t * 55) + 1.1 * np.sin(2 * np.pi * np.cumsum(60 * (1 + 2.0 * np.exp(-t * 40))) / SR) * np.exp(-t * 15)
    for a, g in ((0.16, 0.16), (0.31, 0.10), (0.52, 0.06)): i = int(a * SR); x[i:] += g * filt(r.standard_normal(n - i), 150, 1400) * np.exp(-tt(n - i) * 9)
    return vel * norm(x) * np.minimum(1, t / 0.0006)
def hoof(vel=1.0, seed=1): r = np.random.default_rng(seed); n = int(0.16 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * r.uniform(150, 200) * t) * np.exp(-t * 46) + 0.5 * filt(r.standard_normal(n), 300, 2400) * np.exp(-t * 70))
def snort(vel=1.0, seed=2): r = np.random.default_rng(seed); n = int(0.5 * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 250, 2200) * (0.5 + 0.5 * np.sin(2 * np.pi * 26 * t)) * np.sin(np.pi * t / 0.5) ** 1.4)
def wick(vel=1.0, seed=3): r = np.random.default_rng(seed); n = int(0.4 * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 140, 900) * np.minimum(1, t / 0.03) * np.exp(-t * 11))
def tick(vel=1.0, hi=True): n = int(0.05 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * (3300 if hi else 2650) * t) * np.exp(-t * 160) + 0.6 * filt(nz(n), 2500, 9000) * np.exp(-t * 300))
def crackt(vel=1.0, seed=3):   # wood fibres letting go
    r = np.random.default_rng(seed); n = int(0.7 * SR); x = np.zeros(n)
    for _ in range(16): m = int(r.uniform(0.01, 0.04) * SR); i = int(r.random() ** 0.8 * (n - m)); x[i:i + m] += r.uniform(0.3, 1) * filt(r.standard_normal(m), 400, 4200) * np.exp(-tt(m) * 150)
    return vel * norm(x)
def treefall(vel=1.0, seed=6): r = np.random.default_rng(seed); n = int(1.6 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(44 * (1 + 1.0 * np.exp(-t * 22))) / SR) * np.exp(-t * 5) + 0.55 * filt(r.standard_normal(n), 90, 1200) * np.exp(-t * 8) + 0.22 * filt(r.standard_normal(n), 1200, 6000) * np.exp(-t * 4))
def chop(vel=1.0, seed=6): r = np.random.default_rng(seed); n = int(0.2 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 240 * t) * np.exp(-t * 50) + 0.7 * filt(r.standard_normal(n), 500, 3500) * np.exp(-t * 80))
def rollb(d, vel=1.0, seed=6): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 60, 520) * (0.6 + 0.4 * np.sin(2 * np.pi * 4.2 * t)) + 0.2 * filt(r.standard_normal(n), 500, 1800))
# 1-2. the sun goes out
fx.add(shaped(roar(5.6, 1.0, 5), [(0, .10), (1.2, .30), (2.5, .85), (3.1, 1), (4.6, .85), (5.6, 0)]), 0.0, 0.085); fx.add(shaped(flurry(4.6, 1.0, 7, 16), [(0, .1), (1.6, .5), (2.8, 1), (4.6, .2)]), 0.6, 0.045)
fx.add(shaped(chatter(3.6, 1.0, 5, 12), [(0, 0), (1.4, .6), (3.6, .2)]), 1.4, 0.014, 0.3); fx.add(fade(crowd(1.6, 1.0, 9), 0.25, 0.6), 2.1, 0.020); fx.add(snort(1.0, 4), 3.5, 0.014, 0.4)
# 3. the hill
fx.add(shaped(roar(2.9, 1.0, 11), [(0, .3), (1.4, .8), (2.9, 0)]), 4.95, 0.042, 0.3); fx.add(fade(wind(2.8, 1.0, 12, 480), 0.4, 0.4), 4.9, 0.022); fx.add(lark(1.0, 1.3, 4), 6.0, 0.007, -0.5); fx.add(fade(rustle(2.4, 1.0, 40, 1800, 6000, 9), 0.3, 0.4), 5.0, 0.008)
# 4. the map
fx.add(fade(paper(1.0, 0.4), 0.02, 0.15), 7.52, 0.035); fx.add(whoosh(1.4, 1.0), 7.55, 0.030); fx.add(shaped(flurry(2.8, 1.0, 21, 12), [(0, .2), (1.2, 1), (2.8, .1)]), 7.6, 0.026)
[fx.add(tap(1.0), a, 0.030, p) for a, p in ((8.32, -.2), (9.22, .1))]
# 5. High Street
fx.add(fade(murmur(3.1, 1.0, 9, 10), 0.3, 0.4), 10.4, 0.034); [fx.add(hoof(1.0, 20 + j), 10.7 + 0.29 * j + 0.05 * (j % 2), 0.022, 0.5) for j in range(9)]; fx.add(fade(wheels(2.6, 1.0, 5), 0.4, 0.5), 10.5, 0.014, 0.5); steps(10.6, 6, 0.43, 0.016, -0.4, lambda v, s: footstep(v), 3); fx.add(coo(1.0, 420), 11.3, 0.008, -0.6)
# 6. the cloud that was not a cloud
fx.add(shaped(roar(2.6, 1.0, 15), [(0, 0), (1.2, .3), (2.6, 1)]), 13.4, 0.080); fx.add(shaped(murmur(2.4, 1.0, 19, 16), [(0, .3), (1.6, 1), (2.4, .8)]), 13.4, 0.034); fx.add(fade(crowd(1.5, 1.0, 14), 0.5, 0.5), 14.3, 0.022, -0.2); fx.add(shaped(flurry(1.6, 1.0, 17, 14), [(0, 0), (1.6, 1)]), 14.1, 0.026)
# 7. dark at midday
fx.add(shaped(roar(2.6, 1.0, 17), [(0, .8), (.6, 1), (2.3, 1), (2.6, .7)]), 15.6, 0.070); fx.add(fade(crowd(2.2, 1.0, 17, 1.05), 0.2, 0.4), 15.65, 0.024, 0.2); [fx.add(hoof(1.0, 40 + j), 15.9 + 0.23 * j, 0.042, 0.5 if j % 2 else -0.4) for j in range(8)]; fx.add(snort(1.0, 7), 16.25, 0.018, 0.5); fx.add(snort(1.0, 9), 17.2, 0.020, -0.4)
[fx.add(wick(1.0, 30 + j), 16.56 + 0.09 * j, 0.060, -0.4 + 0.25 * j) for j in range(4)]; fx.add(shaped(flurry(2.2, 1.0, 27, 16), [(0, .6), (2.2, 1)]), 15.65, 0.030)
# 8-11. everywhere
fx.add(fade(flurry(1.75, 1.0, 31, 30), 0.03, 0.15), 17.86, 0.050); fx.add(fade(chatter(1.7, 1.0, 32, 26), 0.05, 0.15), 17.86, 0.030); fx.add(fade(roar(1.8, 1.0, 33), 0.1, 0.2), 17.8, 0.055)
fx.add(fade(chatter(1.3, 1.0, 34, 34), 0.03, 0.1), 19.52, 0.042); fx.add(fade(rustle(1.25, 1.0, 90, 1500, 6500, 8), 0.05, 0.1), 19.5, 0.018); fx.add(creak(0.5, 1.0, 230, 6), 19.75, 0.024, -0.3); fx.add(fade(flurry(1.2, 1.0, 35, 12), 0.05, 0.1), 19.55, 0.030)
for j in range(16): fx.add(tap(1.0), 20.74 + 0.62 * hsh(j, 3), 0.014 + 0.014 * hsh(j, 4), -0.6 + 1.2 * hsh(j, 5))
fx.add(fade(chatter(0.7, 1.0, 36, 22), 0.03, 0.08), 20.72, 0.030); fx.add(fade(flurry(0.7, 1.0, 37, 18), 0.03, 0.08), 20.72, 0.040)
fx.add(fade(flurry(2.1, 1.0, 38, 26), 0.05, 0.3), 21.4, 0.052); fx.add(fade(chatter(2.0, 1.0, 39, 22), 0.05, 0.4), 21.4, 0.022); fx.add(shaped(roar(2.2, 1.0, 41), [(0, .3), (1.1, 1), (2.2, .6)]), 21.4, 0.052)
# 12. the watch
a = 23.58; g = 0.20
while a < 25.7: fx.add(tick(1.0, int(a * 50) % 2 == 0), a, 0.050); a += g; g = max(0.075, g * 0.93) if a < 25.0 else min(0.2, g * 1.12)
fx.add(fade(roar(2.4, 1.0, 43), 0.2, 0.3), 23.45, 0.042); fx.add(jingle(1.0, 5), 23.54, 0.012, -0.2)
# 13. the bench
fx.add(fade(roar(2.3, 1.0, 45), 0.2, 0.3), 25.7, 0.036); fx.add(fade(murmur(2.1, 1.0, 45, 5), 0.2, 0.3), 25.8, 0.018); fx.add(fade(snort(0.8, 12), 0.15, 0.2), 26.75, 0.014, -0.4); fx.add(creak(0.3, 1.0, 340, 9), 25.95, 0.018); [fx.add(coo(1.0, f), a, 0.010, p) for a, f, p in ((26.2, 440, .5), (27.3, 400, -.5))]
# 14. billions
fx.add(shaped(roar(4.6, 1.0, 47), [(0, .4), (1.4, 1), (3.2, 1), (4.6, 0)]), 27.9, 0.066); fx.add(shaped(flurry(4.2, 1.0, 48, 18), [(0, .8), (2.0, .8), (4.2, 0)]), 27.95, 0.040); fx.add(fade(wind(4.3, 1.0, 49, 420), 0.4, 0.6), 27.9, 0.028); fx.add(whoosh(1.5, 1.0), 28.1, 0.030)
# 15. the hunt
fx.add(fade(chatter(0.7, 1.0, 51, 16), 0.05, 0.05), 32.15, 0.024); fx.add(gun(1.0, 2), 32.42, 0.15, -0.35); fx.add(swish(1.0, 0.34, 6), 32.77, 0.10); fx.add(thud(1.0, 9, 90), 33.1, 0.085); fx.add(fade(flurry(1.2, 1.0, 52, 46, 0.4), 0.01, 0.2), 32.8, 0.055); fx.add(fade(chatter(1.0, 1.0, 53, 26), 0.03, 0.2), 32.85, 0.035); fx.add(gun(1.0, 5), 33.28, 0.115, 0.4)
steps(32.95, 4, 0.19, 0.05, 0.0, lambda v, s: footstep(v), 5); fx.add(fade(rustle(0.7, 1.0, 120, 900, 5000, 7), 0.02, 0.1), 33.14, 0.035)
# 16. the railroad
fx.add(fade(rollb(1.15, 1.0, 4), 0.04, 0.1), 33.86, 0.045); fx.add(fade(hiss(1.1, 1.0), 0.1, 0.4), 33.88, 0.016, 0.5); fx.add(bell(hz('A4') * 1.02, 1.2, 1.0), 34.0, 0.020, 0.5); fx.add(bell(hz('A4') * 1.02, 1.0, 1.0), 34.5, 0.018, 0.5); fx.add(thud(1.0, 4, 100), 34.62, 0.050, -0.2); steps(33.95, 4, 0.27, 0.035, 0.1, lambda v, s: boot(v, s), 5); [fx.add(tick(1.0, False), a, 0.014, -0.5) for a in (34.1, 34.17, 34.3, 34.37, 34.43, 34.6, 34.74, 34.8)]
# 17. the trees
for j in range(2): fx.add(scrape(0.40, 1.0, 60 + j), 35.0 + 0.436 * j - 0.18, 0.075, 0.3 * (-1) ** j)
fx.add(crackt(1.0, 3), 35.42, 0.085); fx.add(creak(0.8, 1.0, 150, 8), 35.5, 0.070); fx.add(crackt(1.0, 5), 35.8, 0.070, 0.2); fx.add(shaped(rustle(1.0, 1.0, 160, 700, 4500, 11), [(0, .1), (.9, 1), (1.0, .8)]), 35.62, 0.055); fx.add(treefall(1.0, 6), 36.5, 0.085, 0.1); fx.add(crackt(1.0, 9), 36.5, 0.035)
for j in range(16): fx.add(chop(1.0, 70 + j), 36.0 + 1.75 * hsh(j, 6), 0.022 + 0.018 * hsh(j, 7), -0.8 + 1.6 * hsh(j, 8))
for j in range(5): fx.add(treefall(1.0, 80 + j), 36.75 + 0.21 * j, 0.026, -0.6 + 1.2 * hsh(j, 9))
# 18. the flocks go
fx.add(shaped(flurry(2.2, 1.0, 61, 22, 1.2), [(0, 1), (2.2, .1)]), 37.95, 0.045); fx.add(shaped(roar(2.2, 1.0, 62), [(0, 1), (1.0, .5), (2.0, 0), (2.2, 0)]), 37.9, 0.055); fx.add(tap(1.0), 39.8, 0.035); fx.add(flaps(7, 7.5, 1.0, 9), 39.95, 0.022, 0.2)
# 19. one bird
fx.add(fade(wind(2.6, 1.0, 64, 330), 0.4, 0.4), 40.5, 0.034); fx.add(keck(1.0, 6, 2, 900), 41.02, 0.016, -0.5); fx.add(flaps(9, 7.5, 1.0, 11), 42.15, 0.034, -0.4)
# 20-21. the zoo
fx.add(fade(murmur(2.1, 1.0, 71, 9), 0.3, 0.4), 43.05, 0.030); steps(43.3, 4, 0.44, 0.018, -0.5, lambda v, s: footstep(v), 8); fx.add(lark(1.0, 0.9, 7), 43.2, 0.005, 0.6); fx.add(clink(1.0, 3), 44.4, 0.005, 0.3)
fx.add(fade(murmur(1.8, 1.0, 73, 4), 0.2, 0.5), 45.0, 0.010); fx.add(coo(1.0, 405, 0.6), 45.62, 0.020, 0.05); fx.add(tap(1.0), 46.2, 0.008)
# 22. the empty branch
fx.add(fade(wind(1.5, 1.0, 75, 260), 0.3, 0.4), 46.85, 0.016); fx.add(swish(1.0, 0.8, 9), 47.0, 0.010); fx.add(fade(rustle(0.4, 1.0, 50, 900, 4000, 4), 0.05, 0.1), 47.5, 0.010, 0.4)
# 23. the sky, then nothing in it
fx.add(shaped(roar(4.2, 1.0, 77), [(0, 0), (.9, 1), (2.3, .9), (3.5, .12), (4.2, 0)]), 48.2, 0.046); fx.add(shaped(flurry(3.9, 1.0, 78, 14, 0.7), [(0, .2), (1, 1), (2.6, .7), (3.9, .1)]), 48.3, 0.030); fx.add(flaps(8, 7.2, 1.0, 14), 51.95, 0.024, 0.3)
fx.add(fade(wind(3.6, 1.0, 79, 300), 1.2, 1.4), 51.4, 0.026); fx.add(coo(1.0, 392, 0.7), 53.55, 0.012, -0.1)
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.3), (55.0, 1.3)]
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

def pn(seq, t0, vel=0.3, bt=0.5, pan=0.0, dur=2.6):
    for q, b, v in seq: put(piano(hz(q), dur, vel * v), t0 + b * bt, 1.0, pan)
def fd(seq, t0, vel=0.12, bt=0.5, pan=0.15):
    for q, b, d in seq: put(fiddle(hz(q), d * bt, vel), t0 + b * bt, 1.0, pan)
def hn(seq, t0, vel=0.2, bt=0.5, pan=-0.1):
    for q, b, d in seq: put(horn(hz(q), d * bt, vel), t0 + b * bt, 1.0, pan)
def run(t0, t1, notes, vel=0.16, dt=0.155, fn=None, pan=0.2, grow=0.0):   # wingbeat figure
    j = 0; fn = fn or (lambda f, v: harp(f, 1.0, v))
    while t0 + j * dt < t1 - 0.03: a = t0 + j * dt; put(fn(hz(notes[j % len(notes)]), vel * (1 + grow * (a - t0) / (t1 - t0)) * (1 if j % len(notes) == 0 else 0.7)), a, 1.0, pan * (-1) ** j); j += 1
# 1. the flight figure for the first time, over one held note; it swells until the light goes
st(['D2', 'A2'], 0.0, 2.6, 0.20, 0.10, 0.4, 900); pn([('A4', 0.1, 1), ('D5', 1.0, .9), ('E5', 1.9, .9), ('F5', 2.8, 1), ('A5', 3.7, 1.1)], 0.02, 0.30); put(tremolo(['D4', 'F4', 'A4'], 2.6, 0.20, 9.5, 2200, 2.2, 0.15), 0.1); put(riser(1.7, 0.13, 180, 3200), 1.0); [put(timp(hz('D2'), 0.26 + 0.10 * j), a) for j, a in enumerate((1.6, 2.0, 2.3, 2.5))]
# 2. under it
put(boom(2.6, 0.50, 52, 28), 2.72); st(['D2', 'A2', 'D3', 'F3'], 2.72, 2.0, 0.36, 0.03, 0.5, 1900); low(['D3', 'A3'], 2.75, 2.0, 0.20, 'o', 0.3, 0.6); hn([('A3', 0, 1.3), ('D4', 1.3, 1.2), ('C4', 2.6, 1.5)], 2.8, 0.22); put(swell_cym(1.5, 0.12), 1.3)
# 3-4. the forest: major, wide awake
st(['G2', 'D3', 'B3'], 5.0, 1.3, 0.22, 0.35, 0.3, 1600); st(['C3', 'G3', 'E4'], 6.25, 1.3, 0.22, 0.25, 0.3, 1600); fd([('D5', 0, .5), ('G5', .5, .5), ('A5', 1, .5), ('B5', 1.5, 1.4), ('A5', 3.0, .5), ('G5', 3.5, 1.2)], 5.15, 0.10)
run(5.0, 7.5, ['G3', 'D4', 'G4', 'B4', 'D4', 'G4'], 0.15); st(['D3', 'A3', 'F#4'], 7.5, 1.4, 0.23, 0.2, 0.3, 1700); st(['E3', 'B3', 'G4'], 8.85, 1.4, 0.25, 0.2, 0.3, 1800); run(7.5, 10.2, ['D4', 'F#4', 'A4', 'D5', 'A4', 'F#4'], 0.16, 0.155, None, 0.3, 0.5); hn([('D4', 0, .5), ('G4', .5, .5), ('A4', 1, .5), ('B4', 1.5, 1.2), ('D5', 2.8, 2.0)], 7.7, 0.20, 0.52); put(swell_cym(1.0, 0.07), 9.3)
# 5. Columbus: the same figure as a street tune
B5 = 0.46; pn([('G3', 0, .8), ('D4', 1, .5), ('B3', 2, .6), ('D4', 3, .5), ('C3', 4, .8), ('G3', 5, .5), ('E3', 6, .6)], 10.72, 0.24, B5, -0.2, 0.9); fd([('D5', 0, .5), ('G5', .5, .5), ('A5', 1, .5), ('B5', 1.5, .8), ('A5', 2.5, .25), ('G5', 2.75, .25), ('E5', 3, .8), ('G5', 4, .5), ('A5', 4.5, .9), ('G5', 5.5, .5)], 10.72, 0.115, B5); [put(pizz(hz(q), 0.22), 10.72 + B5 * j) for j, q in enumerate(['G2', 'D3', 'G2', 'D3', 'C3', 'G2'])]
# 6-7. it darkens: the tune stops on a wrong note, the basses climb
st(['Eb3', 'A3'], 13.3, 2.3, 0.17, 0.9, 0.3, 1300); put(tremolo(['D4', 'Eb4', 'A4'], 2.4, 0.16, 10, 2000, 1.6, 0.2), 13.4); [st([r], 13.5 + 0.54 * j, 0.6, 0.16 + 0.04 * j, 0.05, 0.15, 900 + 120 * j) for j, r in enumerate(['A2', 'Bb2', 'C3', 'C#3'])]; put(riser(1.6, 0.13, 160, 2600), 14.0)
put(boom(2.4, 0.46, 52, 28), 15.64); st(['D2', 'A2', 'D3', 'F3', 'A3'], 15.64, 2.0, 0.36, 0.04, 0.4, 1700); low(['D3', 'F3', 'A3'], 15.7, 2.0, 0.22, 'a', 0.25, 0.5); hn([('D4', 0, 1.0), ('F4', 1.0, 1.0), ('E4', 2.0, 1.8)], 15.7, 0.24); [put(timp(hz(q), 0.34), a) for a, q in ((15.64, 'D2'), (16.26, 'D2'), (16.7, 'A2'), (17.2, 'D2'), (17.55, 'D2'))]; put(bigben(hz('D4'), 2.2, 0.06), 16.6)
# 8-11. everywhere: the wingbeat figure in strings, a new chord for each place
run(17.9, 23.3, ['D4', 'F4', 'A4', 'D5', 'E5', 'A4'], 0.17, 0.135, lambda f, v: pizz(f, v), 0.3, 0.4); run(17.9, 23.3, ['D5', 'A4', 'F5', 'A4'], 0.09, 0.27, None, 0.4, 0.6)
for a, d, c in [(17.88, 1.6, ['Bb2', 'F3', 'D4']), (19.5, 1.2, ['C3', 'G3', 'E4']), (20.72, 0.65, ['D3', 'A3', 'F4']), (21.4, 1.0, ['F3', 'C4', 'A4']), (22.4, 1.05, ['G3', 'D4', 'B4'])]: st(c, a, d, 0.27, 0.05, 0.2, 1900); put(timp(hz(c[0]) / (2 if hz(c[0]) > 100 else 1), 0.30), a)
hn([('A4', 0, .5), ('C5', .5, .5), ('D5', 1, .5), ('E5', 1.5, 1.8)], 21.5, 0.18, 0.5); put(swell_cym(1.6, 0.08), 21.8)
# 12-13. waiting: a clock in the piano, everything else holds still
[put(piano(hz('A5' if j % 2 else 'D5'), 0.8, 0.13), 23.58 + 0.36 * j, 1.0, 0.2) for j in range(12)]; put(pad(['D3', 'A3', 'C4'], 2.2, 0.22, 0.4, 0.5), 23.45); put(pad(['Bb2', 'F3', 'A3'], 2.2, 0.20, 0.4, 0.6), 25.7); fd([('D5', 0, 1), ('C5', 1, .6), ('A4', 1.7, 1.6)], 25.95, 0.07, 0.55)
# 14. billions: the figure at full width
put(boom(2.6, 0.40, 55, 30), 27.98); st(['G2', 'D3', 'G3', 'B3', 'D4'], 27.95, 1.5, 0.32, 0.12, 0.3, 2100); st(['C3', 'G3', 'E4', 'G4'], 29.4, 1.3, 0.33, 0.1, 0.3, 2300); st(['D2', 'A2', 'D3', 'F#3', 'A3', 'D4', 'A4'], 30.6, 1.35, 0.42, 0.06, 0.45, 2600); hn([('D4', 0, .5), ('G4', .5, .5), ('A4', 1, .5), ('B4', 1.5, 1.5), ('D5', 3.1, .6), ('E5', 3.8, .7), ('F#5', 4.6, 2.2)], 28.1, 0.27, 0.56); run(28.0, 31.8, ['G3', 'D4', 'G4', 'B4', 'D5', 'B4'], 0.15, 0.135, None, 0.35, 0.7); low(['D3', 'A3', 'D4'], 30.55, 1.2, 0.16, 'a', 0.2, 0.5); put(swell_cym(1.4, 0.13), 29.3); put(cymbal(0.10, 2.2), 30.68)
# 15-17. cut off: drums and low strings, the figure turned upside down
put(timp(hz('D2'), 0.55), 32.42); put(boom(1.4, 0.40, 50, 28), 32.42); put(timp(hz('Eb2'), 0.50), 33.28); [put(frame(0.34 * (1 if j % 3 == 0 else .7), j), 32.42 + 0.215 * j) for j in range(12)]; st(['D2', 'D3'], 32.3, 1.5, 0.28, 0.05, 0.15, 1100); st(['Eb2', 'Eb3', 'Bb3'], 33.85, 1.15, 0.28, 0.04, 0.15, 1200); hn([('A4', 0, .4), ('F4', .4, .4), ('E4', .8, .4), ('D4', 1.2, .9)], 32.85, 0.20, 0.5)
[put(frame(0.36 * (1 if j % 2 == 0 else .7), j), 35.02 + 0.218 * j) for j in range(7)]; st(['D2', 'A2', 'D3'], 35.0, 1.5, 0.28, 0.05, 0.1, 1200); put(riser(0.9, 0.10, 200, 2400), 35.6); put(timp(hz('D2'), 0.62), 36.53); put(boom(2.0, 0.46, 50, 26), 36.53); st(['C2', 'G2', 'Eb3'], 36.55, 1.4, 0.28, 0.02, 0.7, 1000); low(['C3', 'G3'], 36.6, 1.2, 0.14, 'o', 0.2, 0.6)
# 18. the wingbeat loses its notes one at a time
F18 = ['D5', 'A4', 'F5', 'A4', 'E5', 'A4']; keep = [6, 6, 5, 4, 3, 2, 1, 1]
for b in range(8):
    for j in range(6):
        if j < keep[b]: put(harp(hz(F18[j]), 1.0, 0.20 - 0.012 * b), 37.95 + (b * 6 + j) * 0.052 * (1 + 0.0 * b), 1.0, 0.25 * (-1) ** j)
st(['Bb2', 'F3', 'D4'], 37.95, 1.0, 0.24, 0.1, 0.3, 1500); st(['A2', 'E3', 'C4'], 38.95, 0.9, 0.19, 0.1, 0.4, 1200); put(piano(hz('D5'), 2.4, 0.26), 39.8); put(pad(['D3'], 1.4, 0.12, 0.3, 0.6), 39.7)
# 19. the last wild bird: piano, a fiddle far away
pn([('A3', 0, .7), ('D4', .5, .6), ('A4', 1, .9), ('F4', 2, .7), ('E4', 3, .8), ('C4', 3.9, .6)], 40.65, 0.26, 0.58); fd([('A4', 0, 1.2), ('G4', 1.3, .8), ('E4', 2.2, 1.6)], 41.05, 0.055, 0.6, -0.3); put(pad(['A2', 'E3'], 2.3, 0.13, 0.6, 0.5), 40.6)
# 20-22. Martha: the figure, slow, and it does not finish
pn([('F3', 0, .6), ('C4', .5, .5), ('D4', 0, 0), ('A4', 1, .7), ('G3', 2.6, .6), ('D4', 3.1, .5), ('B4', 3.6, .7)], 43.1, 0.24, 0.5); st(['F3', 'C4'], 43.1, 1.2, 0.09, 0.6, 0.4, 1100); st(['G3', 'D4'], 44.4, 0.9, 0.09, 0.4, 0.5, 1100)
pn([('A4', 0, .8), ('D5', 1, .8), ('E5', 2, .8), ('F5', 3, .9)], 45.1, 0.24, 0.47); put(pad(['D3', 'A3'], 1.7, 0.12, 0.4, 0.5), 45.0)
put(piano(hz('D3'), 2.4, 0.20), 47.02); put(piano(hz('A3'), 2.2, 0.14), 47.08)
# 23. once more, for the empty sky
st(['Bb2', 'F3', 'D4'], 48.3, 1.4, 0.24, 0.4, 0.3, 1600); st(['C3', 'G3', 'E4'], 49.7, 1.2, 0.25, 0.2, 0.3, 1700); st(['D2', 'A2', 'D3', 'F3', 'A3'], 50.9, 1.7, 0.26, 0.15, 0.9, 1500); low(['D3', 'A3'], 50.9, 1.3, 0.10, 'o', 0.3, 0.8); hn([('A3', 0, .9), ('D4', 1, .9), ('E4', 2, .9), ('F4', 3, 1.8)], 48.45, 0.17, 0.52); run(48.35, 50.8, ['D4', 'A4', 'D5', 'F5', 'E5', 'A4'], 0.13, 0.155)
pn([('A4', 0, .8), ('D5', 1, .8), ('E5', 2, .7), ('A5', 3.2, .7)], 52.0, 0.26, 0.42, 0.1, 3.0); put(piano(hz('D3'), 3.0, 0.24), 52.35); put(piano(hz('A3'), 3.0, 0.16), 52.4); put(pad(['D3', 'A3', 'F#4'], 1.9, 0.12, 0.5, 0.8), 52.35)
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.0), (55.0, 1.0)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
OUT = [(-0.3, 2.8, .8), (4.8, 7.6, 1), (10.2, 13.5, 1), (19.4, 23.5, .8), (27.8, 38.0, 1), (40.4, 48.4, 1), (48.1, 55.0, .9)]; bed(air(70, 650), OUT, 0.0060, -0.35); bed(air(90, 1400), OUT, 0.0045, 0.35)   # open air
DARK = [(2.6, 5.1, 1), (13.3, 19.6, 1), (23.4, 28.2, .8)]; bed(air(45, 260), DARK, 0.0085, 0.1); bed(air(200, 700), DARK, 0.0025, -0.2)
MAPB = [(7.4, 10.5, 1), (37.8, 40.6, 1)]; bed(air(60, 300), MAPB, 0.0050, 0.0)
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
music_g = 10 ** ((v_db - 11.8 - m_db) / 20)
fx.y *= 2.5; amb *= 4.2
mix = np.stack([voice, voice]) * 0.95 + music * music_g * (1 - 0.38 * duckv) + fx.y * (1 - 0.42 * duckv) + amb * (1 - 0.25 * duckv)
fo = int(1.0 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')


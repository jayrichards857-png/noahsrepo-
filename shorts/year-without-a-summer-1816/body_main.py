# ================= THE YEAR WITHOUT A SUMMER: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original. A small summer tune on a music box is heard first already frozen, in the minor. Cold strings carry it over the snow, a
# question stops it, and for a moment in the bay it plays warm, as it should have been. The mountain shatters it: drums, brass, low voices.
# It climbs with the ash, hangs in the high air, cools a step at a time, turns into a thin hunger theme for piano and strings, walks west with
# a fiddle, is pulled along the thread, and comes home at the end, slow and nearly whole.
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

def ice(d, vel=1.0, seed=3, rate=40, up=0.0):   # frost creeping and ticking
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n)
    for _ in range(int(rate * d)): m = int(r.uniform(0.02, 0.09) * SR); i = int(max(0, r.random() ** (1 / (1 + up))) * max(1, n - m)); u = tt(m); f = r.uniform(2400, 7600); x[i:i + m] += r.uniform(.15, 1) * (np.sin(2 * np.pi * f * u) * np.exp(-u * r.uniform(60, 160)) + 0.5 * filt(r.standard_normal(m), 2500, 9000) * np.exp(-u * 260))
    return vel * norm(x)
def breathe(d=1.0, vel=1.0, seed=4): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 500, 2600) + 0.5 * filt(r.standard_normal(n), 2600, 6000)) * np.sin(np.pi * np.clip(t / d, 0, 1) ** 0.6) ** 1.6
def snowstep(vel=1.0, seed=2):   # a boot packing dry snow
    r = np.random.default_rng(seed); n = int(0.26 * SR); t = tt(n); g = np.clip(np.abs(filt(r.standard_normal(n), 30, 140)) / 0.06, 0, 2.5); return vel * norm(filt(r.standard_normal(n), 500, 3600) * g * np.sin(np.pi * np.clip(t / 0.24, 0, 1)) ** 0.8 + 0.4 * np.sin(2 * np.pi * 80 * t) * np.exp(-t * 40))
def baa(vel=1.0, f=330, d=0.6, seed=2): n = int(d * SR); t = tt(n); fr = f * (1 + 0.05 * np.sin(2 * np.pi * 7.5 * t)); s = 2 * ((np.cumsum(fr) / SR) % 1) - 1; return vel * norm(filt(s, 550, 1100, 2) + 0.6 * filt(s, 1500, 2300, 2)) * np.sin(np.pi * t / d) ** 0.7 * (0.7 + 0.3 * np.sin(2 * np.pi * 7.5 * t))
def blast(vel=1.0, seed=6, d=4.6):   # the mountain opening
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); x = 1.3 * np.sin(2 * np.pi * np.cumsum(30 + 60 * np.exp(-t * 9)) / SR) * np.exp(-t * 1.2) + filt(r.standard_normal(n), 25, 190) * 2.0 * np.exp(-t * 0.8) + 0.8 * filt(r.standard_normal(n), 190, 1500) * np.exp(-t * 2.2) + 0.5 * filt(r.standard_normal(n), 1500, 7000) * np.exp(-t * 12)
    return vel * norm(np.tanh(1.6 * norm(x))) * np.minimum(1, t / 0.003)
def rumble(d, vel=1.0, seed=7, hi=170): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); g = np.clip(0.7 + 6 * filt(r.standard_normal(n), 1, 5), 0.25, 2.2); return vel * norm(filt(r.standard_normal(n), 28, hi) * g + 0.25 * filt(r.standard_normal(n), hi, 900) * g)
def thunder(vel=1.0, seed=5, d=1.9):
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); x = 0.8 * filt(r.standard_normal(n), 900, 8000) * np.exp(-t * 26)
    for a in (0.02, 0.10, 0.23, 0.42): i = int(a * SR); x[i:] += r.uniform(.4, 1) * filt(r.standard_normal(n - i), 45, 700) * np.exp(-tt(n - i) * r.uniform(4, 8)) * 1.6
    return vel * norm(x)
def stones(d, vel=1.0, seed=8, rate=26): r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n); [x.__setitem__(slice(i, i + 2600), x[i:i + 2600] + r.uniform(.2, 1) * filt(r.standard_normal(2600), 200, 2600) * np.exp(-tt(2600) * 90)) for i in r.integers(0, n - 2700, int(rate * d))]; return vel * norm(x)
def rainx(d, vel=1.0, seed=9):
    r = np.random.default_rng(seed); n = int(d * SR); x = 0.55 * filt(r.standard_normal(n), 700, 7500)
    for _ in range(int(90 * d)): m = 700; i = int(r.integers(0, n - m)); u = tt(m); x[i:i + m] += r.uniform(.1, .8) * np.sin(2 * np.pi * np.cumsum(r.uniform(600, 1900) * (1 + 5 * u)) / SR) * np.exp(-u * 260)
    return vel * norm(x)
def husk(d, vel=1.0, seed=6): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); g = np.clip(np.abs(filt(r.standard_normal(n), 25, 90)) / 0.05, 0, 3); return vel * norm(filt(r.standard_normal(n), 900, 7000) * g) * np.sin(np.pi * t / d) ** 0.5
def hoofs(vel=1.0, seed=1): r = np.random.default_rng(seed); n = int(0.18 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * r.uniform(90, 120) * t) * np.exp(-t * 34) + 0.5 * filt(r.standard_normal(n), 200, 1700) * np.exp(-t * 60))
def low_ox(vel=1.0, d=1.1): n = int(d * SR); t = tt(n); u = t / d; fr = 118 * (1 + 0.25 * np.sin(np.pi * u)); s = 2 * ((np.cumsum(fr) / SR) % 1) - 1; return vel * norm(filt(s, 220, 620, 2) + 0.4 * filt(s, 900, 1500, 2)) * np.sin(np.pi * u) ** 0.8
def glassy(vel=1.0, f=2100, d=0.6): n = int(d * SR); t = tt(n); return vel * norm(sum(g * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, g, k in ((1, 1, 9), (1.52, .6, 12), (2.73, .4, 18)))) * np.minimum(1, t / 0.002)
def zipl(d, vel=1.0, seed=5): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 1500, 6500) * (0.55 + 0.45 * np.sin(2 * np.pi * np.cumsum(16 + 30 * np.sin(np.pi * t / d)) / SR))) * np.sin(np.pi * t / d) ** 0.7
# 1. in bed
fx.add(fade(rustle(1.5, 1.0, 45, 700, 4500, 5), 0.1, 0.3), 0.7, 0.045, 0.1); fx.add(fade(wind(2.5, 1.0, 3, 430), 0.05, 0.3), 0.0, 0.030, -0.2); fx.add(breathe(0.95, 1.0, 4), 0.10, 0.030); fx.add(breathe(0.95, 1.0, 7), 1.55, 0.032); fx.add(ice(2.3, 1.0, 5, 26), 0.05, 0.026, 0.2); fx.add(creak(0.4, 1.0, 180, 3), 1.2, 0.016, -0.4)
# 2. the window
steps(2.38, 2, 0.24, 0.030, 0.0, boot, 3); fx.add(creak(0.55, 1.0, 330, 9), 2.60, 0.050); fx.add(thud(1.0, 5, 150), 2.60, 0.040); fx.add(shaped(wind(2.3, 1.0, 11, 520), [(0, 0), (.35, 1), (2.3, .75)]), 2.62, 0.075); fx.add(whoosh(0.6, 1.0), 2.62, 0.045); fx.add(bigben(hz('G3'), 2.6, 1.0), 3.3, 0.016, -0.2); fx.add(fade(murmur(1.6, 1.0, 5, 4), 0.3, 0.3), 3.0, 0.020, 0.2); [fx.add(snowstep(1.0, 20 + j), 3.1 + 0.42 * j, 0.022, 0.3 * (-1) ** j) for j in range(3)]
# 3. in the lane
fx.add(fade(wind(1.6, 1.0, 14, 470), 0.1, 0.2), 4.45, 0.045); fx.add(snowstep(1.0, 31), 4.62, 0.040); fx.add(breathe(0.8, 1.0, 9), 5.05, 0.022); fx.add(fade(murmur(1.4, 1.0, 8, 4), 0.2, 0.3), 4.5, 0.014, 0.4)
# 4. frost on the map
fx.add(fade(paper(1.0, 0.35), 0.02, 0.15), 5.96, 0.035); [fx.add(tap(1.0), a, 0.055, p) for a, p in ((6.18, -.2), (6.9, .2))]; fx.add(shaped(ice(1.6, 1.0, 12, 70), [(0, .3), (.8, 1), (1.6, .6)]), 5.95, 0.050); fx.add(whoosh(0.8, 1.0), 6.25, 0.030)
# 5. the sun you could look at
fx.add(fade(wind(1.8, 1.0, 21, 300), 0.2, 0.3), 7.45, 0.040); fx.add(fade(murmur(1.6, 1.0, 21, 5), 0.2, 0.3), 7.5, 0.022, -0.3); fx.add(fade(crowd(0.9, 1.0, 22, 0.95), 0.2, 0.4), 7.75, 0.010, 0.3); fx.add(fade(rustle(1.5, 1.0, 40, 1500, 6000, 9), 0.2, 0.3), 7.5, 0.012)
# 6. the thermometer falls
fx.add(lark(1.0, 0.8, 4), 9.12, 0.014, -0.5); fx.add(fade(crickets(0.9, 1.0, 3), 0.05, 0.4), 9.1, 0.010, 0.4)
for j in range(20): a = 9.46 + 1.08 * (j / 19); fx.add(click(1.0, 0.012, 1800, 6500), a, 0.020 + 0.0006 * j, 0.25)
fx.add(shaped(wind(1.9, 1.0, 24, 560), [(0, 0), (.5, .3), (1.4, 1), (1.9, .8)]), 9.15, 0.075); fx.add(shaped(ice(1.2, 1.0, 25, 80, 0.8), [(0, .1), (1.2, 1)]), 9.8, 0.048, 0.3)
# 7. the corn
fx.add(shaped(ice(1.75, 1.0, 27, 110), [(0, .5), (.8, 1), (1.75, .4)]), 10.95, 0.060); fx.add(fade(rustle(1.7, 1.0, 130, 900, 5000, 7), 0.1, 0.2), 10.95, 0.040, -0.2); fx.add(fade(wind(1.8, 1.0, 28, 520), 0.1, 0.2), 10.9, 0.050); [fx.add(creak(0.22, 1.0, 420 + 60 * j, 30 + j), 11.05 + 0.3 * j, 0.018, 0.5 * (-1) ** j) for j in range(5)]
# 8. the common
fx.add(fade(wind(1.7, 1.0, 31, 480), 0.1, 0.2), 12.6, 0.050); [fx.add(snowstep(1.0, 40 + j), 12.75 + 0.42 * j, 0.034, 0.2) for j in range(4)]; fx.add(baa(1.0, 320), 13.05, 0.018, -0.5); fx.add(baa(1.0, 390, 0.45), 13.62, 0.012, 0.5); fx.add(bigben(hz('A3'), 2.0, 1.0), 12.72, 0.018); fx.add(fade(murmur(1.5, 1.0, 33, 6), 0.2, 0.2), 12.7, 0.022, -0.2)
# 9. mittens in haying time
[fx.add(snowstep(1.0, 50 + j), 14.35 + 0.37 * j, 0.022 + 0.006 * j, 0.4 - 0.1 * j) for j in range(5)]; [fx.add(scrape(0.32, 1.0, 60 + j), 14.45 + 1.2 * j, 0.026, 0.3) for j in range(2)]; fx.add(fade(rattle(0.6, 1.0, 6), 0.05, 0.2), 14.25, 0.018, -0.3); fx.add(creak(0.3, 1.0, 380, 6), 15.2, 0.014, 0.3); fx.add(fade(wind(2.0, 1.0, 35, 450), 0.2, 0.2), 14.15, 0.040); fx.add(baa(1.0, 350, 0.5), 15.75, 0.010, 0.6)
# 10. the question
fx.add(fade(wind(1.6, 1.0, 37, 400), 0.2, 0.2), 16.1, 0.030); fx.add(swish(1.0, 0.35, 4), 16.18, 0.030); fx.add(breathe(0.7, 1.0, 12), 17.1, 0.018)
# 11. back a year
fx.add(whoosh(1.2, 1.0), 17.68, 0.060); fx.add(fade(paper(1.0, 0.4), 0.02, 0.15), 17.72, 0.030); [fx.add(click(1.0, 0.012, 1500, 5000), 17.9 + 0.055 * j, 0.012) for j in range(11)]; fx.add(shaped(rumble(1.3, 1.0, 41), [(0, 0), (1.3, 1)]), 17.7, 0.040)
# 12. the bay
fx.add(fade(waves(1.6, 1.0, 1.7, 5), 0.15, 0.1), 18.85, 0.060); [fx.add(lark(1.0, 0.5, 30 + j), 18.95 + 0.42 * j, 0.012, (-.6, .5, -.2)[j]) for j in range(3)]; fx.add(fade(murmur(1.45, 1.0, 45, 6), 0.1, 0.05), 18.88, 0.026); fx.add(creak(0.4, 1.0, 210, 5), 19.3, 0.012, -0.5); fx.add(fade(rustle(1.4, 1.0, 50, 900, 4500, 9), 0.1, 0.05), 18.9, 0.014)
# 13. April 10
fx.add(blast(1.0, 6), 20.34, 0.17); fx.add(shaped(rumble(5.4, 1.0, 47, 220), [(0, 0), (.15, 1), (3, .8), (5.4, .4)]), 20.34, 0.085); fx.add(fade(crowd(1.7, 1.0, 48, 1.08), 0.08, 0.5), 20.62, 0.040, -0.1); fx.add(fade(stones(1.8, 1.0, 49, 30), 0.2, 0.3), 20.7, 0.040); fx.add(blast(1.0, 9, 2.6), 21.18, 0.13, 0.3); [fx.add(footstep(1.0), 21.3 + 0.13 * j, 0.040, 0.5 * (-1) ** j) for j in range(8)]
fx.add(thunder(1.0, 5), 21.30, 0.075, 0.2); fx.add(thunder(1.0, 6), 22.0, 0.085, -0.3)
# 14. from the sea
for j, (a, g, p) in enumerate([(22.68, .085, -.3), (23.36, .10, .3), (24.26, .075, .1), (24.8, .095, .4)]): fx.add(thunder(1.0, 60 + j), a, g, p)
fx.add(fade(waves(2.9, 1.0, 1.9, 8), 0.2, 0.2), 22.4, 0.075); [fx.add(creak(0.7, 1.0, 130 + 20 * j, 62 + j), 22.6 + 0.85 * j, 0.040, -0.4) for j in range(3)]; fx.add(blast(1.0, 12, 2.4), 23.02, 0.085, 0.1); fx.add(fade(crowd(1.2, 1.0, 64, 0.8), 0.2, 0.4), 23.2, 0.010, -0.5)
# 15. up the column
fx.add(shaped(rumble(2.7, 1.0, 71, 420), [(0, .8), (1.4, 1), (2.7, .1)]), 25.2, 0.115); fx.add(shaped(wind(2.8, 1.0, 72, 620), [(0, 0), (1.6, .8), (2.8, 1)]), 25.2, 0.070); fx.add(thunder(1.0, 73), 25.6, 0.085, 0.3); fx.add(thunder(1.0, 74), 26.35, 0.07, -0.3); fx.add(fade(stones(1.6, 1.0, 75, 26), 0.1, 0.6), 25.3, 0.030)
# 16. above the weather
fx.add(fade(wind(2.5, 1.0, 76, 700), 0.3, 0.4), 27.85, 0.040); fx.add(shaped(hiss(1.9, 1.0), [(0, 0), (.8, 1), (1.9, .1)]), 28.45, 0.018); fx.add(thunder(1.0, 77), 28.14, 0.022); fx.add(whoosh(1.4, 1.0), 28.45, 0.035)
# 17. sunlight turned back
for j in range(15): fx.add(glassy(1.0, 1500 * 2 ** ((j * 5 % 12) / 12), 0.7), 30.62 + 0.075 * j, 0.012, -0.6 + 0.08 * j); fx.add(swish(1.0, 0.16, 80 + j), 30.45 + 0.075 * j, 0.007, 0.5)
fx.add(fade(bubbles(2.0, 1.0, 9), 0.2, 0.4), 30.3, 0.010)
# 18. a cooler Earth
fx.add(shaped(ice(1.7, 1.0, 85, 60, 0.6), [(0, .1), (1.2, 1), (1.7, .4)]), 32.45, 0.036); fx.add(fade(wind(1.8, 1.0, 86, 260), 0.3, 0.3), 32.35, 0.030)
# 19. Europe in the rain
fx.add(fade(rainx(1.75, 1.0, 9), 0.1, 0.1), 34.05, 0.075); fx.add(thunder(1.0, 87, 2.2), 34.5, 0.026, -0.4); fx.add(fade(rustle(0.7, 1.0, 60, 900, 4500, 8), 0.05, 0.1), 34.5, 0.020, 0.2); fx.add(squelch(0.3, 1.0), 35.1, 0.020, -0.3)
# 20-21. America
fx.add(fade(wind(2.2, 1.0, 88, 380), 0.1, 0.2), 35.72, 0.045); fx.add(fade(rustle(2.1, 1.0, 90, 1200, 6000, 10), 0.1, 0.2), 35.75, 0.030); [fx.add(husk(0.30, 1.0, 90 + j), 36.72 + 0.085 * j, 0.055, 0.2 * (-1) ** j) for j in range(6)]; fx.add(crackle(0.5, 1.0, 30, 6), 36.95, 0.020); [fx.add(tap(1.0), 37.5 + 0.06 * j, 0.010) for j in range(4)]
# 22. the bakery
fx.add(fade(crowd(1.6, 1.0, 95, 1.0), 0.08, 0.2), 37.85, 0.048); fx.add(fade(murmur(1.55, 1.0, 96, 14), 0.05, 0.15), 37.85, 0.045); fx.add(fade(rainx(1.5, 1.0, 97), 0.05, 0.1), 37.85, 0.028); [fx.add(thud(1.0, 98 + j, 160), a, 0.045, p) for j, (a, p) in enumerate(((38.02, -.3), (38.44, .3), (38.9, -.1)))]
# 23. one loaf
fx.add(fade(crackle(1.9, 1.0, 18, 13), 0.1, 0.2), 39.25, 0.050, -0.2); fx.add(clink(1.0, 5), 39.62, 0.010, 0.4); fx.add(creak(0.35, 1.0, 240, 12), 39.9, 0.016, 0.3); fx.add(fade(wind(1.9, 1.0, 101, 360), 0.2, 0.2), 39.25, 0.018); [fx.add(scrape(0.14, 1.0, 102 + j), 39.95 + 0.22 * j, 0.012) for j in range(4)]
# 24. the road west
fx.add(fade(wheels(3.3, 1.0, 14), 0.2, 0.3), 41.05, 0.055, 0.2); [fx.add(creak(0.5, 1.0, 170 + 15 * (j % 3), 110 + j), 41.2 + 0.62 * j, 0.030, 0.25) for j in range(5)]; [fx.add(hoofs(1.0, 120 + j), 41.2 + 0.273 * j + 0.05 * (j % 2), 0.034, 0.25) for j in range(11)]; [fx.add(footstep(1.0), 41.25 + 0.38 * j, 0.022, -0.3 * (-1) ** j) for j in range(8)]; fx.add(low_ox(1.0), 42.35, 0.018, 0.4); fx.add(fade(rustle(3.2, 1.0, 40, 1600, 6500, 14), 0.2, 0.3), 41.05, 0.016); fx.add(fade(wind(3.3, 1.0, 130, 420), 0.3, 0.3), 41.0, 0.030)
# 25. sunset
fx.add(fade(wind(1.4, 1.0, 131, 340), 0.2, 0.2), 44.25, 0.038); fx.add(swish(1.0, 0.35, 9), 44.5, 0.022); fx.add(baa(1.0, 300, 0.6), 45.02, 0.008, 0.6)
# 26. the thread
fx.add(tap(1.0), 45.68, 0.040, -0.2); fx.add(shaped(zipl(1.7, 1.0, 5), [(0, .4), (.8, 1), (1.7, .2)]), 45.72, 0.050); fx.add(whoosh(1.5, 1.0), 45.8, 0.036); fx.add(tap(1.0), 47.36, 0.055); fx.add(shaped(rumble(1.1, 1.0, 141), [(0, 0), (.6, .8), (1.1, 1)]), 47.0, 0.045); fx.add(fade(paper(1.0, 0.3), 0.02, 0.1), 45.62, 0.020)
# 27. what is left
fx.add(fade(wind(3.1, 1.0, 142, 300), 0.4, 1.2), 47.9, 0.040); fx.add(shaped(hiss(3.0, 1.0), [(0, 0), (.8, 1), (3.0, .1)]), 48.0, 0.012); fx.add(shaped(rumble(3.0, 1.0, 143, 130), [(0, 1), (1.2, .5), (3.0, 0)]), 47.95, 0.035); [fx.add(tap(0.8), 49.2 + 0.5 * j, 0.006, 0.3) for j in range(2)]
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.3), (20.75, 1.3), (21.0, .50), (27.5, .50), (27.9, 1.3), (51.0, 1.3)]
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

def box(f, dur=2.2, vel=0.2): return vel * norm(celesta(f, dur, 1.0))
def bx(seq, t0, vel=0.22, bt=0.36, pan=0.1):
    for q, b, v in seq: put(box(hz(q), 2.2, vel * v), t0 + b * bt, 1.0, pan)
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
# the tune: C5 F5 A5 G5 F5 C5 in summer; with an A flat when it freezes
# 1. already frozen
bx([('C5', 0, 1), ('F5', 1, 1), ('G#5', 2, 1), ('G5', 3, .9), ('F5', 4, .9), ('C5', 5.2, .9)], 0.05, 0.30, 0.37); put(tremolo(['F5', 'G#5'], 2.3, 0.060, 7, 5200, 0.3, 0.2), 0.0); st(['F2', 'C3'], 0.0, 2.3, 0.17, 0.2, 0.3, 700); put(riser(1.0, 0.07, 400, 4200), 1.5)
# 2-3. the snow
put(boom(2.4, 0.34, 52, 30), 2.62); st(['F2', 'C3', 'F3', 'G#3', 'C4', 'G4'], 2.62, 1.8, 0.32, 0.12, 0.4, 2100); hn([('C4', 0, 1), ('F4', 1, 1), ('G#4', 2, 1), ('G4', 3, 1.9)], 2.75, 0.17, 0.42); bx([('F5', 0, .8), ('G#5', 1, .8), ('C6', 2, .9), ('G5', 3.2, .8)], 2.95, 0.17, 0.40, 0.4)
st(['C#2', 'G#2', 'F3', 'C4'], 4.5, 1.35, 0.23, 0.12, 0.3, 1500); pn([('F4', 0, .8), ('C5', 1, .8), ('G#4', 2, .8), ('C5', 3, .7)], 4.55, 0.20, 0.36, 0.2)
# 4-5. over the map, then the dim sun
for j in range(10): put(harp(hz(['A#3', 'C#4', 'F4', 'A#4', 'C#5', 'F5', 'C5', 'G#4', 'F4', 'C4'][j]), 1.3, 0.20), 5.97 + 0.15 * j, 1.0, -0.4 + 0.08 * j)
st(['A#2', 'F3', 'C#4'], 5.95, 0.8, 0.22, 0.12, 0.2, 1500); st(['C3', 'G3', 'D#4'], 6.75, 0.8, 0.23, 0.10, 0.2, 1500)
low(['F2', 'C3'], 7.5, 1.4, 0.24, 'o', 0.25, 0.4); put(tremolo(['B3', 'F4'], 1.6, 0.13, 9, 1500, 0.5, 0.2), 7.5); hn([('F3', 0, 1), ('B3', 1, 1.8)], 7.65, 0.20, 0.52); put(timp(hz('F2'), 0.24), 7.52); put(timp(hz('F2'), 0.28), 8.75)
# 6. the glass falls: a line that slides down a step at a time, and a clock
for j, q in enumerate(['F5', 'E5', 'D#5', 'D5', 'C#5', 'C5', 'B4', 'A#4', 'A4', 'G#4']): put(pizz(hz(q), 0.30), 9.30 + 0.135 * j, 1.0, 0.2); put(box(hz(q), 1.0, 0.13), 9.30 + 0.135 * j, 1.0, -0.2)
st(['F3', 'A3', 'C4'], 9.12, 0.45, 0.16, 0.15, 0.3, 1500); st(['F2', 'C3', 'G#3'], 9.75, 1.1, 0.24, 0.3, 0.2, 1200); put(swell_cym(1.0, 0.09), 9.95)
# 7. frost through the corn
put(tremolo(['F4', 'G#4', 'B4'], 1.7, 0.21, 12, 3000, 0.25, 0.15), 10.95); ost(10.95, 12.62, ['F2', 'F2', 'E2', 'D#2'], 0.145, 0.26, 0.5, (0, 0, 12, 0), 1300); hn([('G#4', 0, 1), ('G4', 1, 1), ('F4', 2, 1.6)], 11.1, 0.18, 0.43); put(timp(hz('F2'), 0.34), 10.97); put(timp(hz('F2'), 0.30), 11.9)
# 8-9. New England: the tune on a fiddle over cold strings
st(['C#3', 'G#3', 'F4'], 12.66, 1.45, 0.28, 0.1, 0.3, 1900); fd([('C5', 0, .9), ('F5', 1, .9), ('G#5', 2, .9), ('G5', 3, 1.4)], 12.72, 0.12, 0.37); put(timp(hz('C#2'), 0.26), 12.68)
B = 0.33; fd([('F5', 0, .9), ('D#5', 1, .45), ('C5', 1.5, .45), ('G#4', 2, .9), ('A#4', 3, .45), ('C5', 3.5, 1.6)], 14.24, 0.11, B); [put(pizz(hz(q), 0.26), 14.24 + B * j) for j, q in enumerate(['F2', 'C3', 'F2', 'C3', 'G#2', 'C3'])]; st(['F3', 'C4'], 14.2, 1.8, 0.11, 0.3, 0.3, 1300)
# 10. the question: a chord that does not close
pn([('C#3', 0, .9), ('G#3', .5, .6), ('C4', 1, .7), ('F4', 1.5, .8), ('G4', 2.4, 1)], 16.2, 0.26, 0.38); put(pad(['C#3', 'G#3'], 1.4, 0.16, 0.4, 0.4), 16.2)
# 11. backwards over the map
for j in range(9): put(harp(hz(['C4', 'E4', 'G4', 'C5', 'E5', 'G5', 'C6', 'E6', 'G6'][j]), 1.2, 0.17), 17.74 + 0.115 * j, 1.0, -0.4 + 0.1 * j)
put(riser(1.15, 0.13, 250, 4200), 17.72); st(['C3', 'G3', 'E4'], 17.75, 1.05, 0.20, 0.5, 0.15, 1700)
# 12. the tune as it should have been
[put(wood(hz(q), 0.9, 0.26), 18.92 + 0.19 * j, 1.0, 0.15 * (-1) ** j) for j, q in enumerate(['F4', 'C5', 'F5', 'A5', 'G5', 'F5', 'C5'])]; [put(recorder(hz(q), d, 0.11), a, 1.0, 0.3) for q, a, d in (('C5', 18.95, .3), ('F5', 19.28, .3), ('A5', 19.6, .65))]; st(['F2', 'C3', 'A3'], 18.9, 1.3, 0.17, 0.2, 0.06, 1500)
# 13. shattered
put(boom(3.4, 0.80, 50, 25), 20.34); put(cymbal(0.24, 2.6), 20.34); [put(timp(hz(q), v), a) for a, q, v in ((20.34, 'E2', .75), (20.70, 'E2', .45), (20.88, 'E2', .5), (21.06, 'B2', .55), (21.42, 'E2', .6), (21.78, 'E2', .45), (21.96, 'F2', .55), (22.14, 'E2', .5))]
put(brass(['E2', 'B2', 'E3', 'G3', 'B3', 'F4'], 1.0, 0.50, 0.03, 0.4, 2600), 20.34); put(brass(['F2', 'C3', 'F3', 'G#3', 'C4'], 0.9, 0.42, 0.04, 0.3, 2500), 21.42); ost(20.7, 22.42, ['E2', 'E2', 'F2', 'F2'], 0.09 * 2, 0.40, 0.2, (0, 0, 12, 1), 1900); low(['E3', 'B3', 'E4'], 20.45, 1.8, 0.27, 'a', 0.15, 0.4); put(tremolo(['E5', 'F5', 'B5'], 1.9, 0.15, 13, 4200, 0.1, 0.2), 20.4)
# 14. at sea: the full orchestra, a tune made of the wreck
S = 0.36; [put(field(0.40 * (1 if j % 4 == 0 else .55)), 22.42 + S / 2 * j) for j in range(16)]; ost(22.42, 25.3, ['E2', 'E2', 'C2', 'C2', 'G2', 'G2', 'F2', 'F#2'], S / 2, 0.36, 0.25, (0, 12, 0, 7), 1900)
for a, d, c in ((22.42, .72, ['E3', 'G3', 'B3', 'E4']), (23.14, .72, ['C3', 'G3', 'C4', 'E4']), (23.86, .72, ['G2', 'D3', 'B3', 'D4']), (24.58, .72, ['F2', 'C3', 'A3', 'F4'])): st(c, a, d, 0.34, 0.03, 0.15, 2500); put(timp(hz(c[0]) / (2 if hz(c[0]) > 100 else 1), 0.5), a)
hn([('B3', 0, 1), ('E4', 1, 1), ('G4', 2, 1), ('F#4', 3, .5), ('E4', 3.5, .5), ('D4', 4, 1), ('B4', 5, 1), ('C5', 6, 2)], 22.44, 0.34, S); low(['E3', 'B3'], 22.45, 1.3, 0.18, 'a', 0.1, 0.2); low(['F3', 'C4'], 24.5, 0.8, 0.22, 'a', 0.1, 0.3); put(cymbal(0.12, 2.0), 23.86)
# 15. the climb: every bar a step higher
for j, (r, c) in enumerate((('A2', ['A3', 'C4', 'E4']), ('B2', ['B3', 'D4', 'F#4']), ('C3', ['C4', 'E4', 'G4']), ('D3', ['D4', 'F#4', 'A4']), ('E3', ['E4', 'G#4', 'B4']), ('E3', ['E4', 'B4', 'E5']))): a = 25.32 + 0.43 * j; st([r] + c, a, 0.43, 0.25 + 0.035 * j, 0.03, 0.12, 1900 + 250 * j); put(timp(hz(r) / 2, 0.30 + 0.05 * j), a); [put(harp(hz(c[k % 3]) * (2 if k > 2 else 1), 0.8, 0.12 + 0.01 * j), a + 0.0717 * k, 1.0, 0.3 * (-1) ** k) for k in range(6)]
put(riser(2.0, 0.16, 200, 5200), 25.9); put(swell_cym(1.5, 0.15), 26.4); hn([('E4', 0, 1), ('F#4', 1, 1), ('G4', 2, 1), ('A4', 3, 1), ('B4', 4, 2)], 25.34, 0.26, 0.43)
# 16. the high air: sudden space
put(boom(2.4, 0.30, 55, 32), 27.92); put(voices(['C4', 'E4', 'G4', 'B4'], 2.0, 0.24, 0.12, 0.5, 'a', 4, 5), 27.92); st(['C2', 'G2', 'E4', 'B4'], 27.92, 2.1, 0.25, 0.1, 0.4, 2400); bx([('B5', 0, .8), ('E6', 1, .8), ('G6', 2, .7), ('F#6', 3, .7), ('E6', 4, .7)], 28.1, 0.15, 0.43, 0.3); put(tremolo(['E5', 'B5'], 1.6, 0.06, 6, 5000, 0.5, 0.4), 28.5)
# 17. light bouncing away
for j in range(28): put(box(hz(['C6', 'G5', 'E6', 'B5', 'G6', 'D6', 'E6'][j % 7]), 0.9, 0.12 * (0.7 + 0.3 * hsh(j, 2))), 30.3 + 0.075 * j, 1.0, 0.7 * np.sin(j * 1.3))
st(['A2', 'E3', 'C4', 'G4'], 30.28, 1.05, 0.21, 0.2, 0.3, 1800); st(['F2', 'C3', 'A3', 'E4'], 31.35, 1.0, 0.21, 0.2, 0.3, 1700); [put(pizz(hz(q), 0.24), 30.3 + 0.3 * j) for j, q in enumerate(['A2', 'E3', 'A2', 'E3', 'F2', 'C3', 'F2'])]
# 18. cooler, a step at a time
for j, c in enumerate((['F3', 'A3', 'C4', 'E4'], ['F3', 'G#3', 'C4', 'D#4'], ['D#3', 'G3', 'A#3', 'D4'], ['C#3', 'F3', 'G#3', 'C4'])): st(c, 32.38 + 0.42 * j, 0.42, 0.25 - 0.02 * j, 0.10, 0.25, 1700 - 250 * j); put(piano(hz(c[-1]) * 2, 1.6, 0.17), 32.38 + 0.42 * j, 1.0, 0.2)
# 19-23. hunger: a thin line for piano and strings
H = 0.41; pn([('F2', 0, .9), ('C4', 0, .7), ('F4', 1, .7), ('G#4', 2, .9), ('G4', 3, .7), ('D#3', 4, .8), ('F4', 4, .7), ('C4', 5, .7), ('A#2', 6, .8), ('C#4', 6, .8), ('F4', 7, .6), ('E4', 8, .8), ('C3', 8, .8)], 34.15, 0.29, H)
st(['F2', 'C3'], 34.1, 1.55, 0.18, 0.2, 0.3, 1100); st(['D#2', 'A#2', 'G3'], 35.75, 0.85, 0.18, 0.15, 0.2, 1100); st(['A#2', 'F3', 'C#4'], 36.65, 1.1, 0.21, 0.15, 0.2, 1300); hn([('G#4', 0, 1), ('G4', 1, 1), ('F4', 2, 1.6)], 36.7, 0.10, 0.42, 0.3)
put(timp(hz('C2'), 0.42), 37.87); [put(frame(0.30 * (1 if j % 3 == 0 else .6), j), 37.87 + 0.205 * j) for j in range(7)]; ost(37.87, 39.28, ['C2', 'C#2'], 0.205, 0.30, 0.3, (0, 0, 7, 1), 1400); put(tremolo(['G4', 'C5', 'C#5'], 1.4, 0.16, 11, 2600, 0.2, 0.1), 37.87)
pn([('F3', 0, .7), ('C4', 1, .6), ('G#4', 2, .8), ('G4', 3, .7), ('F4', 4, .8)], 39.35, 0.25, 0.37); put(pad(['F3', 'C4'], 1.7, 0.13, 0.4, 0.4), 39.35); fd([('C5', 0, 1.6), ('G#4', 2, 2.0)], 39.6, 0.045, 0.40, -0.3)
# 24. the road west
R = 0.40; fd([('C5', 0, .9), ('F5', 1, .9), ('G#5', 2, .9), ('G5', 3, .45), ('F5', 3.5, .45), ('D#5', 4, .9), ('C5', 5, .9), ('A#4', 6, .45), ('C5', 6.5, 1.5)], 41.2, 0.115, R); [put(pizz(hz(q), 0.28), 41.2 + R * j) for j, q in enumerate(['F2', 'C3', 'C#3', 'G#2', 'D#3', 'A#2', 'F2', 'C3'])]; [put(tabor(0.20 * (1 if j % 2 == 0 else .55), j % 2 == 1, j), 41.2 + R * j) for j in range(8)]
for a, c in ((41.15, ['F3', 'G#3', 'C4']), (42.0, ['C#3', 'G#3', 'F4']), (42.8, ['D#3', 'A#3', 'G4']), (43.6, ['F3', 'C4', 'G#4'])): st(c, a, 0.8, 0.21, 0.12, 0.2, 1700)
# 25-26. and it all began
st(['C#3', 'G#3', 'F4', 'C5'], 44.4, 1.2, 0.27, 0.15, 0.3, 2100); hn([('F4', 0, 1), ('G#4', 1, 1), ('C5', 2, 1.2)], 44.45, 0.18, 0.38); put(swell_cym(1.0, 0.08), 44.6)
for j in range(17): put(piano(hz(['C#4', 'F4', 'G#4', 'C5', 'F5', 'C5', 'G#4', 'F4'][j % 8]), 1.0, 0.17 * (1 + 0.5 * j / 17)), 45.55 + 0.112 * j, 1.0, -0.4 + 0.05 * j)
st(['A#2', 'F3', 'C#4'], 45.55, 0.95, 0.24, 0.1, 0.2, 1700); st(['C2', 'C3', 'G3', 'E4'], 46.5, 1.35, 0.30, 0.1, 0.25, 2100); put(riser(1.4, 0.12, 200, 3400), 46.5); [put(timp(hz('C2'), 0.18 + 0.045 * j), 46.5 + 0.24 * j) for j in range(6)]
# 27. the tune, slow, nearly whole
put(boom(3.0, 0.46, 50, 28), 47.95); st(['F2', 'C3', 'F3', 'A3', 'C4'], 47.95, 1.9, 0.28, 0.12, 0.8, 1900); low(['F3', 'A3'], 48.0, 1.4, 0.12, 'o', 0.3, 0.7); bx([('C5', 0, .9), ('F5', 1, .9), ('A5', 2, 1), ('G5', 3, .9), ('F5', 4.2, .9)], 48.05, 0.27, 0.40, 0.1); pn([('F3', 0, .8), ('C4', 1, .6), ('C#3', 4.2, .7), ('F4', 5.2, .7)], 48.05, 0.22, 0.40); put(pad(['F3', 'A3', 'C4'], 2.4, 0.15, 0.4, 0.8), 48.4)
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.0), (20.34, 1.0), (20.8, .80), (25.2, .80), (27.6, .9), (27.95, 1.0), (47.9, 1.0), (48.2, 1.15), (51.0, 1.15)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
OUT = [(2.6, 5.98, 1), (7.4, 17.7, 1), (18.8, 20.4, .8), (34.0, 39.3, 1), (41.0, 45.5, 1), (47.9, 51.0, .9)]; bed(air(70, 650), OUT, 0.0060, -0.35); bed(air(90, 1400), OUT, 0.0042, 0.35)   # open air
DARK = [(20.3, 27.9, 1)]; bed(air(35, 180), DARK, 0.0110, 0.0); bed(air(180, 700), DARK, 0.0030, -0.2)
INS = [(-0.3, 2.65, 1), (39.2, 41.1, 1)]; bed(air(60, 420), INS, 0.0050, 0.1); MAPB = [(5.9, 7.55, 1), (17.65, 18.9, 1), (45.45, 48.0, 1)]; bed(air(60, 300), MAPB, 0.0050, 0.0); SPC = [(27.8, 34.1, 1)]; bed(air(40, 220), SPC, 0.0075, 0.0)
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
music_g = 10 ** ((v_db - 11.2 - m_db) / 20)
fx.y *= 2.5; amb *= 4.2
mix = np.stack([voice, voice]) * 0.95 + music * music_g * (1 - 0.38 * duckv) + fx.y * (1 - 0.42 * duckv) + amb * (1 - 0.25 * duckv)
fo = int(1.0 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')


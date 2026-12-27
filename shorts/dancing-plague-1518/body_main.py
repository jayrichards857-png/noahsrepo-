# ================= THE DANCING PLAGUE, 1518: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original. One dance tune in D runs through it, written for the sounds of a town band around 1500: shawms, a pipe, a tabor and a
# hurdy-gurdy. It bursts out of the crowd at 125 beats a minute, the same beat the feet land on. Frau Troffea dances with no tune at all, only her steps.
# Day by day the band piles up behind her; in the guild hall it is worn out and sour; at the shrine it slows and stops; at the end one pipe starts again.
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
def whistle(d, vel=1.0, fs=(440, 554, 659, 830), seed=4): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); b = 1 - 0.05 * np.exp(-t * 16) - 0.05 * np.clip((t - d + 0.2) / 0.2, 0, 1); ph = 2 * np.pi * np.cumsum(b) / SR; return vel * norm(sum(np.sin(f * ph) + 0.3 * np.sin(2 * f * ph) for f in fs) + 0.8 * filt(r.standard_normal(n), 800, 6000)) * np.minimum(1, t / 0.05) * np.clip((d - t) / 0.12, 0, 1)
def fire(d, vel=1.0, seed=6): r = np.random.default_rng(seed); n = int(d * SR); g = np.clip(0.8 + 5 * filt(r.standard_normal(n), 2, 9), 0.3, 2); return vel * norm(filt(r.standard_normal(n), 60, 520) * g + 0.35 * filt(r.standard_normal(n), 520, 3500) * g + 0.5 * crackle(d, 1.0, 34, seed + 3)[:n])
def cheer(d, vel=1.0, seed=8): r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n); t = tt(n); [x.__iadd__(r.uniform(.4, 1) * filt(2 * ((np.cumsum(r.uniform(190, 460) * (1 + 0.12 * np.sin(2 * np.pi * r.uniform(.5, 1.6) * t + r.uniform(0, 6)))) / SR) % 1) - 1, 500, 2700, 2) * np.clip(np.sin(2 * np.pi * r.uniform(.4, .9) * t + r.uniform(0, 6)) + .5, 0, 1)) for _ in range(16)]; return vel * norm(norm(x) + 0.35 * norm(filt(r.standard_normal(n), 700, 4000)))
def pbell(f, d=4.5, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * m * t + k) * np.exp(-t * q) for k, (m, a, q) in enumerate([(0.5, .55, .6), (1, 1, .8), (1.189, .6, 1.2), (1.5, .35, 1.6), (2, .7, 1.7), (2.52, .25, 2.6), (3.01, .25, 3.2), (4.1, .18, 5)]))) * np.minimum(1, t / 0.003)
def hoof(vel=1.0, seed=1, f=210): r = np.random.default_rng(seed); n = int(0.13 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * r.uniform(.9, 1.1) * t) * np.exp(-t * 55) + 0.5 * filt(r.standard_normal(n), 200, 1700) * np.exp(-t * 60)) * np.minimum(1, t / 0.0015)
def trot(t0, t1, vol, pan=0.0, dt=0.17, seed=0): [fx.add(hoof(1.0, seed + j), t0 + j * dt + 0.02 * hsh(j, seed), vol * (0.7 + 0.5 * hsh(j, seed + 1)), pan) for j in range(int((t1 - t0) / dt))]
def field(vel=1.0, seed=1):   # the deep side drum of a marching company
    r = np.random.default_rng(seed); n = int(0.45 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(98 * (1 + 0.6 * np.exp(-t * 40))) / SR) * np.exp(-t * 11) + 0.5 * filt(r.standard_normal(n), 500, 4200) * np.exp(-t * 26)) * np.minimum(1, t / 0.0015)
B = 0.48
def stomp(t0, t1, vol, k=5, div=1, seed=0, pan=0.5):   # many feet landing near the beat, never quite together
    j = int(np.ceil(t0 / (B / div) - 1e-6))
    while j * B / div < t1:
        for q in range(k): a = j * B / div + 0.075 * (hsh(j * 7 + q, seed) - .3); fx.add(boot(1.0, 300 + (j * 5 + q) % 40), max(0, a), vol * (0.45 + 0.75 * hsh(j + 3 * q, seed + 1)) * (1 if j % div == 0 else .55), pan * (2 * hsh(j + q, seed + 2) - 1))
        j += 1
def steps1(ts, vol, pan=0.0, seed=0): [fx.add(boot(1.0, 340 + seed + j % 9), a, vol * (.8 + .4 * hsh(j, seed)), pan) for j, a in enumerate(ts)]
def rainf(d, vel=1.0, seed=4): r = np.random.default_rng(seed); n = int(d * SR); x = 0.8 * filt(r.standard_normal(n), 900, 7500) + 0.3 * filt(r.standard_normal(n), 200, 900); m = 700; [x.__setitem__(slice(i, i + m), x[i:i + m] + r.uniform(1, 4) * filt(r.standard_normal(m), 700, 5200) * np.exp(-tt(m) * 420)) for i in r.integers(0, n - m, int(70 * d))]; return vel * norm(x)
def clatter(vel=1.0, d=0.5, rate=23, seed=3): n = int(d * SR); x = np.zeros(n + 2000); [x.__setitem__(slice(int(j / rate * SR), int(j / rate * SR) + 900), x[int(j / rate * SR):int(j / rate * SR) + 900] + (.4 + .6 * hsh(j, seed)) * woodblock(1.0, 1150 + 260 * np.sin(j * .5))[:900]) for j in range(int(d * rate))]; return vel * norm(x)   # a stork clapping its bill
def hammer(vel=1.0, seed=1): r = np.random.default_rng(seed); n = int(0.22 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 310 * r.uniform(.94, 1.06) * t) * np.exp(-t * 38) + 0.7 * np.sin(2 * np.pi * 165 * t) * np.exp(-t * 30) + 0.8 * filt(r.standard_normal(n), 900, 6000) * np.exp(-t * 130) + 0.25 * np.sin(2 * np.pi * 2350 * t) * np.exp(-t * 45))
def moan(d, vel=1.0, seed=2): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); f = r.uniform(120, 230) * (1 + 0.10 * np.sin(np.pi * t / d) - 0.12 * t / d + 0.01 * np.sin(2 * np.pi * 5 * t)); s = 2 * ((np.cumsum(f) / SR) % 1) - 1; return vel * norm(filt(s, 220, 780, 2) + 0.15 * filt(r.standard_normal(n), 500, 2600)) * np.sin(np.pi * t / d) ** 1.4
def handbell(vel=1.0, f=1480, d=1.3): return vel * norm(pbell(f, d, 1.0) + 0.3 * pbell(f * 2.76, d, 1.0))
# 1. market day: a bell, a murmur, one woman already turning; then every foot in the square
fx.add(fade(murmur(2.0, 1.0, 5, 9), 0.05, 0.3), 0.0, 0.034); fx.add(pbell(hz('A3'), 3.0), 0.02, 0.020, -0.4); steps1([0.02, 0.49, 0.96, 1.43], 0.050, 0.1); fx.add(silk(0.5, 1.0, 60), 0.35, 0.030, 0.2); fx.add(silk(0.5, 1.0, 61), 1.2, 0.030, 0.2); fx.add(shaped(whoosh(0.7, 1.0), [(0, 0), (.5, 1), (.7, .2)]), 1.4, 0.040)
stomp(1.92, 5.3, 0.060, 7, 2, 1); fx.add(fade(crowd(2.0, 1.0, 12, 1.15), 0.02, 0.6), 1.93, 0.070); fx.add(fade(murmur(3.2, 1.0, 6, 14), 0.2, 0.3), 2.2, 0.026); fx.add(slam(1.0, 6), 1.92, 0.05)
[fx.add(silk(0.25, 1.0, 62 + j), 3.6 + 0.14 * j, 0.022, (-.5, 0, .5)[j]) for j in range(3)]; fx.add(shaped(whoosh(0.9, 1.0), [(0, .2), (.6, 1), (.9, 0)]), 4.45, 0.030)
# 3. the tanners' quay
fx.add(fade(waves(3.3, 1.0, 1.6, 8, 2600), 0.15, 0.15), 5.42, 0.046, 0.1); [fx.add(squelch(0.32, 1.0), 5.7 + 0.95 * j, 0.018, -0.5) for j in range(3)]; [fx.add(gull(1.0, 0.4), a, 0.008, p) for a, p in ((6.0, .5), (7.9, -.4))]; [fx.add(scrape(0.3, 1.0, 14 + j), 5.8 + 0.8 * j, 0.010, -0.6) for j in range(4)]; fx.add(creak(0.6, 1.0, 130, 15), 6.6, 0.014, -0.4); fx.add(fade(murmur(3.0, 1.0, 9, 5), 0.3, 0.3), 5.6, 0.012, 0.4)
# 4. over the roofs: the wind, the big bell, storks clapping their bills
fx.add(fade(wind(1.7, 1.0, 21, 480), 0.12, 0.2), 8.66, 0.060); fx.add(bigben(hz('D3'), 3.0, 1.0), 8.80, 0.060, 0.0); fx.add(clatter(1.0, 0.55), 9.05, 0.026, -0.4); fx.add(clatter(1.0, 0.45, 25, 8), 9.72, 0.018, 0.5); [fx.add(flap(0.35, 1.0, 9), a, 0.022, p) for a, p in ((8.95, -.4), (9.5, .2))]
# 5. the map
fx.add(fade(paper(1.0, 0.45), 0.02, 0.15), 10.20, 0.050); fx.add(shaped(scrape(0.4, 1.0, 22), [(0, .2), (.2, 1), (.4, 0)]), 10.42, 0.012); fx.add(swish(1.0, 0.2, 5), 10.50, 0.026, 0.1); fx.add(thud(1.0, 23, 210), 10.72, 0.075, 0.1); fx.add(tap(1.0), 10.72, 0.060, 0.1); fx.add(ping(1400, 1.0, 1.0, 0.3), 10.74, 0.006, 0.1)
# 6-7. a foot that taps by itself: no tune, only her shoes on the stones
fx.add(fade(murmur(1.2, 1.0, 30, 6), 0.2, 0.7), 11.8, 0.018); steps1([12.12, 12.60], 0.125, 0.0, 3); steps1([12.96 + 0.24 * j for j in range(12)], 0.120, 0.0, 5); [fx.add(silk(0.4, 1.0, 64 + j), 13.0 + 0.7 * j, 0.030, 0.2 * (-1) ** j) for j in range(4)]; fx.add(fade(crowd(0.7, 1.0, 31, 1.1), 0.03, 0.4), 13.25, 0.030, 0.3); fx.add(shutter(1.0) * 0 + shutter(1.0), 13.75, 0.006, -0.5); fx.add(fade(murmur(1.9, 1.0, 32, 9), 0.3, 0.3), 13.8, 0.022)
# 8. six days in three seconds: the bell for each dusk, more feet for each dawn
for j in range(6): a = 15.86 + 0.44 * j; fx.add(pbell(hz('D4'), 1.0), a, 0.018, -0.4 + 0.15 * j); fx.add(whoosh(0.32, 1.0), a + 0.24, 0.020 + 0.003 * j, 0.4 * (-1) ** j); [fx.add(boot(1.0, 350 + j * 4 + q), a + 0.12 * q + 0.05 * hsh(q, j), 0.030 + 0.007 * j, 0.7 * (2 * hsh(q + 4 * j, 3) - 1)) for q in range(2 + j)]
fx.add(shaped(murmur(2.9, 1.0, 33, 12), [(0, .3), (2.9, 1)]), 15.75, 0.026)
# 9. more than thirty
stomp(18.62, 20.0, 0.062, 7, 2, 4); [fx.add(silk(0.4, 1.0, 70 + j), 18.75 + 0.45 * j, 0.026, 0.5 * (-1) ** j) for j in range(3)]; fx.add(fade(murmur(1.5, 1.0, 35, 12), 0.1, 0.2), 18.6, 0.030)
# 10. the quill
fx.add(pen(1.45, 1.0, 5), 20.12, 0.075, 0.2); fx.add(paper(1.0, 0.25), 20.06, 0.026); fx.add(fade(crackle(1.6, 1.0, 9, 36), 0.1, 0.1), 20.06, 0.012, -0.5)
# 11. hundreds
stomp(21.6, 24.1, 0.066, 11, 2, 6, 0.8); fx.add(fade(crowd(2.5, 1.0, 37, 1.1), 0.1, 0.3), 21.65, 0.055); fx.add(fade(murmur(2.5, 1.0, 38, 16), 0.1, 0.3), 21.65, 0.030); fx.add(shaped(wind(2.5, 1.0, 39, 560), [(0, .1), (1.5, 1), (2.5, .7)]), 21.7, 0.040); fx.add(pbell(hz('A3'), 2.6), 22.98, 0.026, 0.2)
# 12. the council
fx.add(fade(murmur(2.2, 1.0, 40, 6), 0.1, 0.15), 24.2, 0.034); fx.add(gavel(1.0, 2), 24.22, 0.040, -0.2); fx.add(clink(1.0, 41), 24.75, 0.018, 0.4); fx.add(bubbles(0.5, 1.0, 12), 24.85, 0.010, 0.4); [fx.add(silk(0.22, 1.0, 72 + j), 25.1 + 0.12 * j, 0.020, -.4 + .3 * j) for j in range(3)]; fx.add(paper(1.0, 0.25), 25.6, 0.022, -0.2); fx.add(creak(0.4, 1.0, 180, 42), 25.9, 0.016, 0.2)
# 13. a stage goes up, on the beat
[fx.add(hammer(1.0, 50 + j), a, g, p) for j, (a, g, p) in enumerate(((26.4, .10, -.1), (26.64, .055, -.5), (26.88, .10, -.1), (27.12, .055, -.5), (27.36, .10, -.1)))]; [fx.add(shaped(scrape(0.3, 1.0, 55 + j), [(0, 0), (.12, 1), (.3, 0)]), 26.45 + 0.374 * j, 0.034 if j % 2 else 0.024, 0.45) for j in range(3)]; fx.add(fade(murmur(1.1, 1.0, 56, 8), 0.1, 0.1), 26.4, 0.022); fx.add(thud(1.0, 57, 120), 26.7, 0.030, 0.3)
# 14. and the pipers play
stomp(27.5, 29.4, 0.046, 6, 2, 9); fx.add(fade(crowd(1.8, 1.0, 58, 1.15), 0.05, 0.3), 27.55, 0.028); [fx.add(thud(1.0, 60 + j, 95), 27.6 + 0.48 * j, 0.026, -0.2) for j in range(4)]
# 15. the guild hall: feet that drag
[fx.add(shaped(scrape(0.34, 1.0, 62 + j), [(0, 0), (.1, 1), (.34, 0)]), 29.5 + 0.31 * j + 0.08 * hsh(j, 2), 0.022, 1.2 * hsh(j, 3) - .6) for j in range(7)]; [fx.add(moan(0.9, 1.0, 66 + j), a, 0.016, p) for j, (a, p) in enumerate(((29.6, -.5), (30.3, .5), (31.0, -.2)))]; fx.add(fade(fire(2.3, 1.0, 69), 0.15, 0.15), 29.42, 0.026, 0.3); stomp(29.4, 31.7, 0.024, 4, 1, 12); fx.add(fade(murmur(2.3, 1.0, 70, 7), 0.15, 0.15), 29.42, 0.022)
# 16. rain, an empty bowl, and a foot under the table
fx.add(fade(rainf(2.2, 1.0, 71), 0.12, 0.1), 31.74, 0.030, 0.0); fx.add(shaped(rumble(1.4, 1.0, 72, 150), [(0, .1), (.15, 1), (1.4, 0)]), 33.48, 0.070); fx.add(fade(crackle(2.1, 1.0, 12, 73), 0.1, 0.1), 31.8, 0.018, 0.4); fx.add(clink(1.0, 74), 32.2, 0.012, 0.2); fx.add(creak(0.4, 1.0, 150, 75), 32.4, 0.020, -0.2); [fx.add(footstep(1.0), a, 0.11, -0.15) for a in (33.0, 33.48, 33.72)]
# 17. the side chapel
fx.add(fade(murmur(1.2, 1.0, 76, 5), 0.2, 0.2), 33.92, 0.026); fx.add(pbell(hz('A4'), 1.6), 34.42, 0.014, 0.3); fx.add(fade(crackle(1.2, 1.0, 7, 77), 0.1, 0.1), 33.92, 0.010)
# 18. the granary door
fx.add(fade(rainf(3.05, 1.0, 78), 0.1, 0.15), 35.12, 0.062); [fx.add(squelch(0.25, 1.0), 35.4 + 0.52 * j, 0.022, 0.6 * (-1) ** j) for j in range(5)]; fx.add(fade(murmur(2.8, 1.0, 79, 7), 0.2, 0.2), 35.2, 0.026); fx.add(silk(0.4, 1.0, 80), 35.8, 0.026, 0.3); fx.add(slam(1.0, 7), 36.35, 0.022, 0.2); fx.add(clink(1.0, 81), 36.9, 0.010, -0.3)
# 19. the wagon road
trot(38.2, 39.95, 0.034, -0.1, 0.25, 82); fx.add(fade(wheels(1.8, 1.0, 83), 0.1, 0.1), 38.16, 0.036); [fx.add(creak(0.4, 1.0, 110 + 20 * j, 84 + j), 38.3 + 0.6 * j, 0.028, 0.2) for j in range(3)]; [fx.add(lark(1.0, 0.9, 87 + j), a, 0.008, p) for j, (a, p) in enumerate(((38.3, .6), (39.2, -.6)))]; fx.add(handbell(1.0), 38.9, 0.010, 0.4); [fx.add(boot(1.0, 88 + j), 38.25 + 0.24 * j, 0.018, 0.4 * (-1) ** j) for j in range(7)]
# 20. slower, slower, still
steps1([39.98, 40.10, 40.22, 40.36, 40.54, 40.78], 0.060, 0.0, 9); steps1([41.02], 0.034, 0.1, 10); fx.add(silk(0.4, 1.0, 89), 40.1, 0.022, 0.2); fx.add(handbell(1.0, 1480, 1.8), 40.98, 0.016, 0.3); fx.add(fade(murmur(1.3, 1.0, 90, 4), 0.3, 0.3), 40.0, 0.012)
# 21. the archive
fx.add(fade(paper(1.0, 0.5), 0.02, 0.2), 41.42, 0.055, 0.3); fx.add(creak(0.4, 1.0, 170, 91), 41.6, 0.014, 0.3); fx.add(paper(1.0, 0.25), 42.35, 0.026, 0.3); fx.add(thud(1.0, 92, 150), 43.95, 0.014, 0.3)
# 22. five hundred years in one breath
fx.add(shaped(wind(1.5, 1.0, 93, 420), [(0, .4), (.6, 1), (1.5, 0)]), 44.42, 0.046); fx.add(rev_cymbal(0.6, 1.0), 44.42, 0.024); fx.add(fade(murmur(4.0, 1.0, 94, 11), 0.5, 0.6), 44.95, 0.026); fx.add(ping(2350, 0.5, 1.0, 0.2), 45.30, 0.008, -0.4); fx.add(ping(2350, 0.5, 1.0, 0.2), 45.44, 0.008, -0.4); [fx.add(clink(1.0, 95 + j), a, 0.011, 0.5) for j, a in enumerate((45.25, 46.3, 47.1))]
# 23. his own foot
[fx.add(boot(1.0, 100 + j), a, g, 0.0) for j, (a, g) in enumerate(((47.52, .060), (48.0, .095), (48.24, .06), (48.48, .10)))]; steps1([48.72 + 0.24 * j for j in range(6)], 0.090, 0.0, 12); stomp(49.4, 50.05, 0.030, 4, 2, 15); fx.add(silk(0.4, 1.0, 104), 48.6, 0.026); fx.add(silk(0.4, 1.0, 105), 49.5, 0.026)
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.0), (50.05, 1.0), (50.12, 0.0), (50.4, 0.0)]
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
def ff(seq, t0, vel=0.10, bt=0.36, pan=0.2):   # a wooden fife, an octave above where it is written
    for q, b, d in seq: put(recorder(hz(q) * 2, d * bt * 0.94, vel), t0 + b * bt, 1.0, pan)
def drums(t0, t1, dt, vel=0.2, pat=(1, 0, .45, .45, .8, 0, .5, .3)):   # the company's drum: long roll figures on the snare, the deep drum on one
    j = 0
    while t0 + j * dt < t1 - 0.02:
        g = pat[j % len(pat)]
        if g: put(tabor(vel * g, True, 300 + j), t0 + j * dt, 1.0, 0.25)
        if j % 8 == 0: put(field(vel * 1.25), t0 + j * dt, 1.0, -0.1)
        j += 1
def hrp(seq, t0, dt, vel=0.19, dur=1.5): [put(harp(hz(q), dur, vel), t0 + dt * j, 1.0, -0.45 + 0.9 * j / max(1, len(seq) - 1)) for j, q in enumerate(seq)]
RISE = [('D4', 0, .9), ('G4', 1, .9), ('A4', 2, .5), ('B4', 2.5, .5), ('D5', 3, 1.4), ('E5', 4.5, .5), ('D5', 5, .9), ('B4', 6, 1.6)]
def shawm(f, dur, vel=0.2):   # a loud double reed: narrow pulse through a nasal formant
    n = int(dur * SR); t = tt(n); v = 1 + 0.006 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - .12) / .15, 0, 1) - 0.03 * np.exp(-t * 42); ph = np.cumsum(f * v) / SR; x = ((ph % 1) < .20) - .20; x = filt(x.astype(float), 650, 3300, 2) + 0.7 * filt(x.astype(float), 1050, 1600, 2) + 0.35 * filt(x.astype(float), 150, 900, 2)
    return vel * norm(x) * np.minimum(1, t / 0.018) * np.clip((dur - t) / 0.04, 0, 1)
def gurdy(notes, dur, vel=0.2, buzz=0.48, k=0.5):   # hurdy-gurdy drones; the buzzing bridge speaks on the beat
    n = int(dur * SR); t = tt(n); x = np.zeros(n); r = np.random.default_rng(4)
    for i, q in enumerate(notes): f = hz(q); x += filt(2 * ((np.cumsum(f * (1 + 0.0025 * np.sin(2 * np.pi * (1.9 + .3 * i) * t + i))) / SR) % 1) - 1, 90, 2600, 2) * (1 if i == 0 else .7)
    b = np.exp(-((t % buzz) * 11)) + 0.6 * np.exp(-(((t - buzz * .5) % buzz) * 16)); x = norm(x) * (0.72 + 0.12 * np.sin(2 * np.pi * 3.1 * t)) + k * norm(filt(x * (1 + .4 * r.standard_normal(n)), 1500, 5200, 2)) * b
    return vel * norm(x) * np.minimum(1, t / 0.05) * np.clip((dur - t) / 0.08, 0, 1)
def pipe(f, dur, vel=0.12): return recorder(f, dur, vel)
def tune(fn, seq, t0, vel, bt=B, pan=0.0, tr=1.0, leg=0.92):
    for q, b, d in seq: put(fn(hz(q) * tr, d * bt * leg, vel), t0 + b * bt, 1.0, pan)
def beat(t0, t1, vel=0.2, pat=(1, 0, .4, .5), seed=0):   # tabor: the pattern runs in eighths from a beat of the grid
    j = 0
    while t0 + j * B / 2 < t1 - 0.02:
        g = pat[j % len(pat)]
        if g: put(tabor(vel * g, j % 4 == 2, seed + j), t0 + j * B / 2, 1.0, 0.12)
        j += 1
def deep(ts, vel): [put(field(vel), a) for a in ts]
AA = [('D5', 0, 1), ('A4', 1, .5), ('D5', 1.5, .5), ('E5', 2, .5), ('F5', 2.5, .5), ('E5', 3, .5), ('D5', 3.5, .5), ('C5', 4, 1), ('G4', 5, .5), ('C5', 5.5, .5), ('D5', 6, 1), ('A4', 7, 1)]
BB = [('F5', 0, 1), ('E5', 1, .5), ('F5', 1.5, .5), ('G5', 2, .5), ('F5', 2.5, .5), ('E5', 3, .5), ('C5', 3.5, .5), ('D5', 4, .5), ('E5', 4.5, .5), ('C5', 5, .5), ('A4', 5.5, .5), ('D5', 6, 2)]
def cut(seq, a, b): return [(q, s - a, min(d, b - s)) for q, s, d in seq if a <= s < b]
# 1. a held breath, one far pipe; and then the band
put(gurdy(['D3', 'A3'], 1.95, 0.15, B, 0.2), 0.0, 1.0, -0.2); tune(pipe, [('D5', 0, 1), ('A4', 1, .5), ('D5', 1.5, .5), ('E5', 2, .5), ('F5', 2.5, .5), ('E5', 3, .9)], 0.0, 0.085, B, 0.3); put(tremolo(['A4', 'A#4'], 1.5, 0.08, 9, 3000, 0.8, 0.03), 0.4); put(riser(1.4, 0.13, 300, 5200), 0.50); deep([0.0, 0.48, 0.96, 1.44, 1.68], 0.16)
put(boom(2.6, 0.55, 54, 29), 1.92); put(cymbal(0.12, 2.0), 1.92); put(gurdy(['D2', 'A2', 'D3', 'A3'], 3.5, 0.30, B, 0.6), 1.92, 1.0, -0.25); tune(shawm, cut(AA, 0, 7), 1.92, 0.21, B, 0.2); tune(shawm, cut([('A4', 0, 1), ('F4', 1, .5), ('A4', 1.5, .5), ('C5', 2, .5), ('D5', 2.5, .5), ('C5', 3, .5), ('A4', 3.5, .5), ('G4', 4, 1), ('E4', 5, .5), ('G4', 5.5, .5), ('F4', 6, 1)], 0, 7), 1.92, 0.13, B, -0.3); beat(1.92, 5.3, 0.34); deep([1.92 + .96 * j for j in range(4)], 0.36)
put(tremolo(['D#4', 'A4', 'D5'], 1.7, 0.13, 11, 2400, 0.5, 0.1), 3.68); st(['D2', 'G#2', 'D3'], 3.65, 1.7, 0.20, 0.4, 0.15, 1100)
# 3. he tells it: lute and plucked strings
L = 0.48; [put(lute(hz(q), 1.3, 0.24), 5.52 + 0.24 * j, 1.0, -0.2) for j, q in enumerate(['D3', 'A3', 'D4', 'F4', 'C3', 'G3', 'C4', 'E4', 'A#2', 'F3', 'A#3', 'D4', 'A2'])]; tune(pipe, [('A4', 0, 1.5), ('D5', 1.5, .5), ('C5', 2, 1), ('E5', 3, 1), ('D5', 4, 2.4)], 5.76, 0.055, L, 0.3); st(['D3', 'A3'], 5.45, 1.9, 0.12, 0.3, 0.4, 1200); st(['A#2', 'F3', 'D4'], 7.44, 0.9, 0.17, 0.3, 0.2, 1500); put(swell_cym(0.9, 0.10), 7.85); st(['A2', 'E3', 'C#4'], 8.1, 0.7, 0.20, 0.2, 0.12, 1700)
# 4-5. the city, wide; then the map, counted out in single notes
put(boom(2.2, 0.36, 52, 30), 8.76); hn([('D4', 0, 1), ('A4', 1, 1), ('G4', 2, .6), ('F4', 2.6, 1)], 8.78, 0.30, 0.40); st(['D2', 'A2', 'F3', 'D4', 'A4'], 8.74, 0.85, 0.32, 0.05, 0.2, 2400); st(['A#2', 'F3', 'D4', 'G4'], 9.55, 0.75, 0.30, 0.06, 0.2, 2300); hrp(['D4', 'F4', 'A4', 'D5', 'F5', 'A5'], 8.80, 0.08, 0.15)
[put(pizz(hz(q), 0.30), 10.32 + 0.12 * j, 1.0, 0.2 * (-1) ** j) for j, q in enumerate(['G3', 'D4', 'G4', 'A#4', 'A4', 'E4', 'C#4', 'A3', 'A2', 'E3', 'A3', 'C#4'])]; st(['G2', 'D3', 'A#3'], 10.28, 0.7, 0.20, 0.1, 0.2, 1500); st(['A2', 'E3', 'C#4'], 10.95, 0.8, 0.22, 0.1, 0.12, 1500); put(timp(hz('A2') / 2, 0.30), 10.72)
# 6-7. nothing to dance to: a cold note, and her shoes
put(tremolo(['D5', 'D#5'], 1.3, 0.06, 7, 5200, 0.4, 0.2), 11.9); put(pad(['D2', 'A2'], 4.0, 0.17, 0.8, 0.3), 11.9)
ost(12.96, 15.72, ['D2', 'D2', 'D#2', 'D2', 'F2', 'E2'], 0.24, 0.26, 0.8, (0, 0, 1, 0), 1100); [put(frame(0.20 + 0.03 * j, j), 13.44 + 0.48 * j) for j in range(5)]; put(tremolo(['A4', 'A#4', 'D#5'], 1.9, 0.13, 12, 3000, 1.0, 0.05), 13.8); low(['D3', 'D#3'], 13.9, 1.8, 0.11, 'o', 0.7, 0.2); put(riser(1.0, 0.10, 300, 4200), 14.75)
# 8. day one, day two, day three: the band piles up
D = 0.44; W = [15.86 + D * j for j in range(6)]
[put(timp(hz('D2'), 0.32 + 0.05 * j), a) for j, a in enumerate(W)]; [put(tabor(0.22 + 0.03 * j, False, j), W[j] + D * q / 4, 1.0, 0.1) for j in range(1, 6) for q in range(0, 4, 2 if j < 3 else 1)]; put(gurdy(['D3', 'A3'], 2.7, 0.22, D, 0.6), W[0], 1.0, -0.3)
tune(pipe, [(q, b, d) for q, b, d in AA if b < 4], W[2], 0.10, D, 0.3); tune(shawm, [('D5', 0, .5), ('F5', .5, .5), ('E5', 1, .5), ('G5', 1.5, .5), ('F5', 2, .5), ('G#5', 2.5, .5), ('A5', 3, .45)], W[4] - D * .5, 0.13, D, 0.1); st(['D2', 'G#2', 'D3', 'F3'], W[3], 1.4, 0.24, 0.5, 0.06, 1900); put(riser(1.2, 0.12, 300, 5000), 17.4)
# 9. more than thirty
tune(shawm, cut(BB, 0, 3), 18.72, 0.20, B, 0.2); tune(shawm, [('D5', 0, 1), ('C5', 1, .5), ('D5', 1.5, .5), ('E5', 2, .5), ('D5', 2.5, .5)], 18.72, 0.13, B, -0.3); put(gurdy(['D2', 'A2', 'D3'], 1.4, 0.28, B, 0.6), 18.66, 1.0, -0.25); beat(18.72, 20.05, 0.34); deep([18.72, 19.68], 0.38); put(boom(1.4, 0.40, 54, 30), 18.70); st(['D3', 'F3', 'A3'], 18.68, 1.3, 0.18, 0.05, 0.1, 1800)
# 10. pen and ink
[put(lute(hz(q), 1.1, 0.23), 20.16 + 0.16 * j, 1.0, 0.15) for j, q in enumerate(['A#2', 'F3', 'D4', 'A4', 'G4', 'D4', 'C3', 'G3', 'E4'])]; put(tremolo(['D4', 'F4'], 1.4, 0.07, 8, 2400, 0.8, 0.05), 20.2); put(swell_cym(0.7, 0.12), 20.92)
# 11. hundreds: everyone
put(boom(3.0, 0.62, 54, 28), 21.6); put(cymbal(0.16, 2.4), 21.6); tune(shawm, cut(AA, 0, 5), 21.6, 0.21, B, 0.25); tune(shawm, [('F5', 0, 1), ('D5', 1, .5), ('F5', 1.5, .5), ('G5', 2, .5), ('A5', 2.5, .5), ('G5', 3, .5), ('F5', 3.5, .5), ('E5', 4, 1)], 21.6, 0.13, B, -0.3); put(gurdy(['D2', 'A2', 'D3', 'A3'], 2.5, 0.28, B, 0.6), 21.6, 1.0, -0.25); beat(21.6, 24.05, 0.38, (1, .4, .5, .6)); deep([21.6 + .48 * j for j in range(5)], 0.40)
put(brass(['D2', 'A2', 'D3', 'F3'], 1.3, 0.38, 0.04, 0.2, 2200), 21.6); put(brass(['A#1', 'F2', 'D3', 'G#3'], 1.0, 0.46, 0.04, 0.2, 2500), 23.0); low(['D4', 'F4', 'A4'], 21.7, 1.2, 0.20, 'a', 0.1, 0.2); low(['D4', 'G#4', 'A#4'], 23.0, 1.0, 0.24, 'a', 0.05, 0.3); put(cymbal(0.12, 1.6), 23.04)
# 12. the council: a bassoon with no idea
[put(bassoon(hz(q), d, 0.22), 24.24 + a, 1.0, -0.2) for q, a, d in (('D3', 0, .2), ('A2', .24, .2), ('D3', .48, .2), ('F3', .72, .34), ('E3', 1.08, .2), ('G#2', 1.32, .5))]; [put(pizz(hz(q), 0.30), 24.36 + 0.24 * j, 1.0, 0.2) for j, q in enumerate(['A3', 'D4', 'F4', 'A3', 'C4', 'E4', 'D4'])]; put(tremolo(['G#4', 'B4'], 0.7, 0.08, 9, 2600, 0.2, 0.1), 25.5); put(pizz(hz('D3'), 0.4), 26.16); put(pizz(hz('G#3'), 0.36), 26.16)
# 13-14. hammers for a count-in; then the pipers, in the bright key, a shade too cheerful
[put(tabor(0.26, j % 2 == 1, j), 26.4 + 0.24 * j, 1.0, 0.1) for j in range(4)]; put(riser(0.7, 0.07, 400, 4000), 26.7)
tune(shawm, [('D5', 0, 1), ('A4', 1, .5), ('D5', 1.5, .5), ('E5', 2, .5), ('F#5', 2.5, .5), ('E5', 3, .5), ('D5', 3.5, .5)], 27.36, 0.25, B, 0.25); tune(shawm, [('F#4', 0, 1), ('E4', 1, .5), ('F#4', 1.5, .5), ('G4', 2, .5), ('A4', 2.5, .5), ('G4', 3, .5), ('F#4', 3.5, .5)], 27.36, 0.16, B, -0.3); put(gurdy(['D3', 'A3', 'D4'], 2.0, 0.25, B, 0.7), 27.36, 1.0, -0.2); beat(27.36, 29.3, 0.40, (1, .3, .6, .6)); deep([27.36, 28.32], 0.40)
# 15. the same tune, worn out
def tired(f, dur, vel=0.2): n = int(dur * SR); x = shawm(f, dur, vel); g = 1 - 0.035 * tt(n) / dur; i = np.cumsum(g); return np.interp(i, np.arange(n), x)
tune(tired, [('D5', 0, 1.3), ('A4', 1.3, .7), ('D5', 2, .7), ('D#5', 2.7, .7), ('D5', 3.4, 1.2)], 29.56, 0.10, 0.46, 0.4, 0.5); put(gurdy(['D2', 'A2', 'G#2'], 2.3, 0.26, 0.77, 0.4), 29.42, 1.0, -0.2); [put(field(0.34 - 0.03 * j), 29.5 + 0.77 * j) for j in range(3)]; st(['D2', 'G#2', 'D3', 'F3'], 29.42, 2.2, 0.20, 0.3, 0.3, 1000); fd([('F5', 0, 1.2), ('E5', 1.2, 1.2), ('D#5', 2.4, 1.6)], 29.7, 0.065, 0.5, -0.4)
# 16. a poor house: one fiddle, and under it the beat finds a foot
fd([('A4', 0, 1.3), ('D5', 1.3, .7), ('C5', 2, 1.0), ('A#4', 3, 1.8)], 31.86, 0.095, 0.44, 0.1); st(['D2', 'A2', 'F3'], 31.74, 1.1, 0.18, 0.3, 0.3, 900); st(['A#1', 'F2', 'D3'], 32.8, 1.1, 0.19, 0.3, 0.2, 900); [put(frame(0.20, j), a) for j, a in enumerate((33.0, 33.48, 33.72))]
# 17. before the saint
put(organ(['D3', 'A3', 'D4', 'F4'], 1.2, 0.17, 0.3), 33.92); low(['D3', 'A3', 'D4'], 33.94, 0.62, 0.24, 'o', 0.12, 0.2); low(['C3', 'G3', 'E4'], 34.54, 0.6, 0.24, 'a', 0.1, 0.2)
# 18. the queue: slow steps down
st(['D2', 'A2', 'F3', 'D4'], 35.12, 0.95, 0.23, 0.12, 0.25, 1200); st(['C2', 'G2', 'E3', 'C4'], 36.0, 0.95, 0.22, 0.15, 0.25, 1200); st(['A#1', 'F2', 'D3', 'A#3'], 36.9, 1.2, 0.23, 0.15, 0.4, 1200); fd([('F5', 0, 1), ('E5', 1, 1), ('D5', 2, 1), ('C5', 3, .7), ('A#4', 3.7, 1.6)], 35.2, 0.085, 0.5, 0.15); [put(timp(hz('D2'), 0.20), 35.14 + 0.88 * j) for j in range(4)]
# 19. on foot and by wagon, to the shrine
[put(frame(0.32 if j % 2 == 0 else .16, j), 38.18 + 0.24 * j) for j in range(8)]; low(['D3', 'A3'], 38.2, 0.9, 0.21, 'o', 0.1, 0.2); low(['F3', 'C4'], 39.1, 0.85, 0.22, 'o', 0.1, 0.2); st(['D3', 'A3', 'F4'], 38.16, 0.9, 0.20, 0.1, 0.2, 1600); st(['F2', 'C3', 'A3'], 39.06, 0.9, 0.22, 0.1, 0.2, 1700); tune(pipe, [('D5', 0, 1), ('F5', 1, .5), ('E5', 1.5, .5), ('D5', 2, .5), ('C5', 2.5, 1)], 38.4, 0.055, B, 0.35)
# 20. the pipe runs out of breath
[put(pipe(hz(q), d, v), a, 1.0, 0.1) for q, a, d, v in (('D5', 39.98, .22, .10), ('A4', 40.22, .13, .09), ('D5', 40.37, .18, .085), ('E5', 40.58, .24, .075), ('D5', 40.88, .75, .06))]; put(tabor(0.20, False, 1), 39.98); put(tabor(0.14, False, 2), 40.36); put(tabor(0.09, False, 3), 40.8); put(pad(['D3', 'A3', 'F#4'], 1.4, 0.16, 0.6, 0.4), 40.45)
# 21. written down
pn([('D3', 0, .8), ('A4', 0, .7), ('D5', 1, .7), ('C5', 2, .7), ('A#2', 2, .8), ('F4', 2.5, .5), ('A4', 3, .6), ('G4', 4, .7), ('G2', 4, .8), ('D4', 4.5, .5), ('A4', 5, .6), ('A2', 6, .8), ('E4', 6, .6), ('C#5', 6.5, .5)], 41.48, 0.27, 0.44, 0.1); st(['D3', 'A3', 'F4'], 41.45, 0.95, 0.16, 0.25, 0.3, 1500); st(['A#2', 'F3', 'D4'], 42.32, 0.95, 0.20, 0.15, 0.3, 1700); st(['G2', 'D3', 'A#3'], 43.2, 0.95, 0.17, 0.2, 0.3, 1400); st(['A2', 'E3', 'G3'], 44.0, 0.6, 0.15, 0.2, 0.2, 1300)
# 22. the street empties, and fills
put(pad(['D3', 'A3', 'E4'], 1.7, 0.21, 0.3, 0.4), 44.42); hrp(['D4', 'A4', 'D5', 'E5', 'F#5', 'A5', 'D6'], 44.84, 0.07, 0.16); put(glock(hz('A6') / 2, 1.4, 0.12), 45.0, 1.0, 0.3); put(swell_cym(0.6, 0.09), 44.45); st(['G2', 'D3', 'B3', 'F#4'], 45.05, 0.95, 0.20, 0.15, 0.3, 1900)
# 23. nobody knows; and one pipe starts again
st(['E3', 'B3', 'D4'], 45.92, 0.85, 0.17, 0.2, 0.25, 1500); st(['A2', 'E3', 'G3', 'D4'], 46.75, 1.0, 0.18, 0.2, 0.15, 1500); [put(lute(hz(q), 1.0, 0.19), 45.98 + 0.24 * j, 1.0, -0.2) for j, q in enumerate(['E3', 'B3', 'D4', 'A2', 'E3', 'G3', 'D4'])]; put(tremolo(['A4', 'A#4'], 0.8, 0.06, 8, 3000, 0.4, 0.02), 47.1)
tune(pipe, cut(AA, 0, 1.5), 48.48, 0.15, B, 0.2); tune(pipe, [('D5', 1.5, .5), ('E5', 2, .5), ('F5', 2.5, .5), ('E5', 3, .3)], 48.48, 0.15, B, 0.2); put(gurdy(['D3', 'A3'], 1.2, 0.20, B, 0.5), 48.92, 1.0, -0.2); beat(48.48, 50.05, 0.26, (.8, 0, .5, .4)); tune(shawm, [('D5', 1.5, .5), ('E5', 2, .5), ('F5', 2.5, .5), ('E5', 3, .3)], 48.48, 0.10, B, -0.2); deep([48.96, 49.44, 49.92], 0.24)
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.15), (1.85, 1.15), (1.92, 1.35), (5.2, 1.2), (5.5, 1.35), (8.6, 1.3), (8.8, 1.15), (11.6, 1.15), (12.0, 1.4), (15.6, 1.15), (18.6, 1.3), (20.0, 1.2), (20.2, 1.4), (21.4, 1.2), (21.6, 1.25), (24.0, 1.2), (24.3, 1.3), (27.2, 1.25), (27.4, 1.35), (29.3, 1.3), (29.6, 1.35), (31.6, 1.5), (32.0, 1.9), (33.8, 1.6), (34.2, 1.4), (38.0, 1.45), (39.8, 1.3), (40.2, 1.6), (41.3, 1.4), (41.6, 1.2), (45.8, 1.3), (47.4, 1.5), (48.4, 1.9), (50.05, 1.9), (50.12, 0.0), (50.4, 0.0)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
OUT = [(-0.3, 10.3, 1), (11.8, 20.1, 1), (21.6, 24.2, 1), (26.4, 29.45, 1), (35.1, 41.3, .9), (44.4, 50.1, 1)]; bed(air(70, 650), OUT, 0.0060, -0.35); bed(air(90, 1400), OUT, 0.0042, 0.35)   # open air
WATER = [(5.4, 8.8, 1)]; bed(air(200, 1900), WATER, 0.0045, 0.2)
INS = [(10.2, 11.85, 1), (20.05, 21.7, 1), (24.15, 26.45, 1), (29.4, 35.15, 1), (41.3, 44.5, 1)]; bed(air(60, 420), INS, 0.0050, 0.1)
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


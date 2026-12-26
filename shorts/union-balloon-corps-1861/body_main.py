# ================= EYES IN THE SKY, 1861-1863: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original. One tune climbs through it (D, G, A, B, up to D, E, D, B: a balloon leaving the ground), written for the sounds of an army camp:
# fife, fiddle, field drum and horns over strings. It marches, turns to G minor over the enemy lines, becomes a telegraph key, a slow river song,
# loses its footing as the last balloon comes down, and is played whole at the end.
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
def shiphorn(d, vel=1.0, f=98, seed=3): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); s = sum(a * np.sin(2 * np.pi * f * k * (1 + 0.002 * np.sin(2 * np.pi * 4 * t)) * t + k) for k, a in ((1, 1), (2, .8), (3, .7), (4, .45), (5, .35), (6, .2), (1.498, .6), (2.996, .4))); return vel * norm(s + 0.12 * filt(r.standard_normal(n), 300, 3500)) * np.minimum(1, t / 0.09) * np.clip((d - t) / 0.16, 0, 1)
def whistle(d, vel=1.0, fs=(440, 554, 659, 830), seed=4): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); b = 1 - 0.05 * np.exp(-t * 16) - 0.05 * np.clip((t - d + 0.2) / 0.2, 0, 1); ph = 2 * np.pi * np.cumsum(b) / SR; return vel * norm(sum(np.sin(f * ph) + 0.3 * np.sin(2 * f * ph) for f in fs) + 0.8 * filt(r.standard_normal(n), 800, 6000)) * np.minimum(1, t / 0.05) * np.clip((d - t) / 0.12, 0, 1)
def fire(d, vel=1.0, seed=6): r = np.random.default_rng(seed); n = int(d * SR); g = np.clip(0.8 + 5 * filt(r.standard_normal(n), 2, 9), 0.3, 2); return vel * norm(filt(r.standard_normal(n), 60, 520) * g + 0.35 * filt(r.standard_normal(n), 520, 3500) * g + 0.5 * crackle(d, 1.0, 34, seed + 3)[:n])
def chuff(vel=1.0, seed=1, d=0.24): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 90, 1700) + 0.35 * filt(r.standard_normal(n), 1700, 6000)) * np.minimum(1, t / 0.012) * np.exp(-t * 13)
def cheer(d, vel=1.0, seed=8): r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n); t = tt(n); [x.__iadd__(r.uniform(.4, 1) * filt(2 * ((np.cumsum(r.uniform(190, 460) * (1 + 0.12 * np.sin(2 * np.pi * r.uniform(.5, 1.6) * t + r.uniform(0, 6)))) / SR) % 1) - 1, 500, 2700, 2) * np.clip(np.sin(2 * np.pi * r.uniform(.4, .9) * t + r.uniform(0, 6)) + .5, 0, 1)) for _ in range(16)]; return vel * norm(norm(x) + 0.35 * norm(filt(r.standard_normal(n), 700, 4000)))
def pbell(f, d=4.5, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * m * t + k) * np.exp(-t * q) for k, (m, a, q) in enumerate([(0.5, .55, .6), (1, 1, .8), (1.189, .6, 1.2), (1.5, .35, 1.6), (2, .7, 1.7), (2.52, .25, 2.6), (3.01, .25, 3.2), (4.1, .18, 5)]))) * np.minimum(1, t / 0.003)
def hoof(vel=1.0, seed=1, f=210): r = np.random.default_rng(seed); n = int(0.13 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * r.uniform(.9, 1.1) * t) * np.exp(-t * 55) + 0.5 * filt(r.standard_normal(n), 200, 1700) * np.exp(-t * 60)) * np.minimum(1, t / 0.0015)
def trot(t0, t1, vol, pan=0.0, dt=0.17, seed=0): [fx.add(hoof(1.0, seed + j), t0 + j * dt + 0.02 * hsh(j, seed), vol * (0.7 + 0.5 * hsh(j, seed + 1)), pan) for j in range(int((t1 - t0) / dt))]
def rope(d=0.8, vel=1.0, f=70, seed=4):   # a wet hemp line taking the strain
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(creak(d, 1.0, f, seed)[:n] * 0.8 + 0.5 * filt(r.standard_normal(n), 300, 1500) * np.clip(np.abs(filt(r.standard_normal(n), 6, 26)) / .08, 0, 2)) * np.sin(np.pi * t / d) ** 0.6
def wicker(d=0.5, vel=1.0, seed=5):   # a basket shifting its weight: many small dry ticks
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n); m = 420
    for _ in range(int(46 * d)): i = r.integers(0, n - m); x[i:i + m] += r.uniform(.2, 1) * filt(r.standard_normal(m), 900, 4600) * np.exp(-tt(m) * r.uniform(260, 600))
    return vel * norm(x + 0.5 * norm(creak(d, 1.0, 160, seed + 1)[:n]))
def snd(vel=1.0, down=True, k=0): m = 1100; return vel * norm(filt(np.random.default_rng(k).standard_normal(m), 900, 7000) * np.exp(-tt(m) * 400) + 0.6 * np.sin(2 * np.pi * (2250 if down else 1700) * tt(m)) * np.exp(-tt(m) * 260) + 0.4 * np.sin(2 * np.pi * 620 * tt(m)) * np.exp(-tt(m) * 180))
def aero(d, vel=1.0, seed=2, f=39):   # a small four-cylinder engine with two slow wooden propellers
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); ph = np.cumsum(f * (1 + 0.012 * np.sin(2 * np.pi * 3.1 * t))) / SR; pop = np.exp(-(ph % 1) * 7) * (0.8 + 0.4 * (np.floor(ph) % 4 == 0)); x = filt(pop * (1 + 0.5 * r.standard_normal(n)), 45, 900, 2) + 0.35 * filt(r.standard_normal(n), 200, 2600) * pop
    return vel * norm(x * (0.72 + 0.28 * np.sin(2 * np.pi * 15 * t)))
def silkf(d, vel=1.0, seed=6): r = np.random.default_rng(seed); n = int(d * SR); g = np.clip(0.4 + 7 * filt(r.standard_normal(n), 1, 7), 0, 2.4); return vel * norm(filt(r.standard_normal(n), 350, 3800) * g + 0.5 * filt(r.standard_normal(n), 90, 400) * g)   # a great cloth bag moving in the air
def bubble(d, vel=1.0, seed=7): return vel * norm(bubbles(d, 1.0, 30))
def field(vel=1.0, seed=1):   # the deep side drum of a marching company
    r = np.random.default_rng(seed); n = int(0.45 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(98 * (1 + 0.6 * np.exp(-t * 40))) / SR) * np.exp(-t * 11) + 0.5 * filt(r.standard_normal(n), 500, 4200) * np.exp(-t * 26)) * np.minimum(1, t / 0.0015)
MORSE = json.load(open('morse.json'))
# 1. in the basket, a thousand feet up
fx.add(shaped(wind(2.6, 1.0, 3, 470), [(0, .8), (1.6, 1), (2.6, .5)]), 0.0, 0.070, -0.2); fx.add(wicker(0.6, 1.0, 5), 0.10, 0.050, -0.3); fx.add(rope(0.9, 1.0, 66, 4), 0.55, 0.040, 0.4); fx.add(shaped(silkf(2.4, 1.0, 6), [(0, .5), (1, 1), (2.4, .4)]), 0.0, 0.020, 0.2); fx.add(wicker(0.4, 1.0, 9), 1.35, 0.045, 0.2); fx.add(swish(1.0, 0.24, 4), 1.72, 0.030); fx.add(click(1.0, 0.016, 700, 3500), 2.12, 0.034, 0.1); fx.add(gull(1.0, 0.42), 0.95, 0.010, -0.5)
# 2. up she goes
fx.add(fade(cheer(2.0, 1.0, 153), 0.12, 0.35), 2.55, 0.050, -0.1); fx.add(fade(murmur(2.1, 1.0, 8, 12), 0.1, 0.2), 2.5, 0.030); [fx.add(rope(0.7, 1.0, 58 + 9 * j, 11 + j), 2.6 + 0.55 * j, 0.052, 0.5 * (-1) ** j) for j in range(3)]; fx.add(shaped(silkf(2.0, 1.0, 12), [(0, .4), (1, 1), (2, .5)]), 2.5, 0.032); [fx.add(boot(1.0, 13 + j), 2.62 + 0.21 * j, 0.020, 0.5 * (-1) ** j) for j in range(9)]
# 3. through the telescope: close, dry, a long way off
fx.add(fade(wind(1.95, 1.0, 16, 620), 0.08, 0.15), 4.55, 0.042); fx.add(shaped(scrape(0.5, 1.0, 17), [(0, .2), (.2, 1), (.5, 0)]), 4.62, 0.016, 0.1); fx.add(fade(murmur(1.8, 1.0, 18, 7), 0.2, 0.2), 4.6, 0.010, 0.2); [fx.add(field(0.8), 4.95 + 0.3 * j, 0.010, 0.4) for j in range(5)]
# 4-5. the Mall, and Thaddeus Lowe
fx.add(fade(murmur(3.4, 1.0, 20, 11), 0.2, 0.2), 6.45, 0.040); [fx.add(lark(1.0, 1.1, 21 + j), a, 0.010, p) for j, (a, p) in enumerate(((6.5, -.5), (8.2, .5)))]; trot(6.9, 8.3, 0.016, -0.5, 0.19, 22); fx.add(fade(wheels(1.5, 1.0, 23), 0.3, 0.3), 6.9, 0.018, -0.5); fx.add(fade(claps(1.2, 1.0, 24, 60), 0.1, 0.4), 8.6, 0.026, 0.2); fx.add(rope(0.7, 1.0, 74, 25), 8.7, 0.034, -0.4); fx.add(shaped(silkf(1.2, 1.0, 26), [(0, .5), (.6, 1), (1.2, .5)]), 8.55, 0.020)
# 6. the President's office
fx.add(fade(paper(1.0, 0.5), 0.02, 0.15), 9.86, 0.045); fx.add(tap(1.0), 10.12, 0.030, -0.2); [fx.add(click(1.0, 0.014, 900, 3500), 9.95 + 0.5 * j, 0.016, 0.4) for j in range(5)]; fx.add(creak(0.5, 1.0, 190, 28), 11.02, 0.020, 0.2); fx.add(silk(0.3, 1.0, 29), 10.4, 0.018, -0.2); fx.add(fade(crackle(2.3, 1.0, 9, 30), 0.2, 0.2), 9.8, 0.010, -0.5)
# 7. the telegram
fx.add(fade(paper(1.0, 0.42), 0.02, 0.12), 12.20, 0.070); fx.add(paper(1.0, 0.22), 12.95, 0.020, 0.2); [fx.add(snd(1.0, True, j), 12.32 + d, 0.018, 0.4) for j, d in enumerate((0, .12, .24, .48, .60, .84, .96))]
# 8. the hill
fx.add(whoosh(0.9, 1.0), 13.52, 0.036); fx.add(shaped(scrape(0.5, 1.0, 32), [(0, .2), (.25, 1), (.5, 0)]), 13.7, 0.014); [fx.add(field(0.9), 13.75 + 0.18 * j, 0.012, 0.4) for j in range(4)]; fx.add(whoosh(0.8, 1.0), 14.35, 0.034, 0.1); fx.add(shaped(silkf(0.9, 1.0, 33), [(0, 0), (.4, 1), (.9, .2)]), 14.4, 0.018)
# 9. chief aeronaut
fx.add(paper(1.0, 0.3), 15.72, 0.045); fx.add(silk(0.35, 1.0, 35), 16.0, 0.022, 0.2); fx.add(paper(1.0, 0.25), 16.5, 0.032, 0.2); [fx.add(click(1.0, 0.014, 900, 3500), 15.3 + 0.5 * j, 0.014, -0.4) for j in range(4)]; fx.add(boot(1.0, 36), 15.35, 0.024, 0.3); fx.add(creak(0.4, 1.0, 170, 37), 16.95, 0.016)
# 10. gas
fx.add(shaped(hiss(1.95, 1.0), [(0, .3), (.4, 1), (1.95, .8)]), 17.4, 0.042, -0.3); fx.add(fade(bubble(1.9), 0.1, 0.2), 17.42, 0.020, -0.4); fx.add(shaped(silkf(1.95, 1.0, 38), [(0, .4), (1.2, 1), (1.95, .8)]), 17.4, 0.055, 0.1); fx.add(rope(0.8, 1.0, 60, 39), 18.3, 0.040, 0.4); [fx.add(thud(1.0, 40 + j, 120), a, 0.030, p) for j, (a, p) in enumerate(((17.6, -.4), (18.35, .4), (18.95, -.2)))]; fx.add(fade(murmur(1.9, 1.0, 43, 7), 0.1, 0.2), 17.4, 0.020)
# 11. up a thousand feet
fx.add(fade(cheer(1.6, 1.0, 155), 0.05, 0.9), 19.40, 0.060); fx.add(shaped(wind(3.3, 1.0, 45, 560), [(0, .1), (1.6, .8), (3.3, 1)]), 19.35, 0.100); [fx.add(rope(0.8, 1.0, 62 + 8 * j, 46 + j), 19.45 + 0.7 * j, 0.044 - 0.008 * j, 0.5 * (-1) ** j) for j in range(4)]; fx.add(wicker(0.7, 1.0, 50), 19.5, 0.045); fx.add(shaped(silkf(3.2, 1.0, 51), [(0, 1), (1.4, .6), (3.2, .4)]), 19.35, 0.030); [fx.add(gull(1.0, 0.45), a, 0.012, p) for a, p in ((21.1, -.5), (22.0, .5))]
# 12. the column on the road
fx.add(fade(wind(2.3, 1.0, 53, 500), 0.15, 0.15), 22.5, 0.075); [fx.add(field(0.9), 22.62 + 0.27 * j, 0.016 * (1 if j % 4 == 0 else .7), 0.4) for j in range(8)]; fx.add(fade(wheels(2.0, 1.0, 54), 0.3, 0.3), 22.6, 0.012, 0.3); fx.add(wicker(0.5, 1.0, 55), 23.3, 0.030, -0.4); fx.add(rope(0.8, 1.0, 64, 56), 24.0, 0.022, -0.3)
# 13. the narrator, aloft
fx.add(fade(wind(2.4, 1.0, 57, 450), 0.15, 0.15), 24.75, 0.055); fx.add(wicker(0.5, 1.0, 58), 24.9, 0.034, 0.3); fx.add(rope(0.7, 1.0, 72, 59), 25.8, 0.022, -0.4); fx.add(gull(1.0, 0.42), 26.2, 0.010, 0.5)
# 14-15. the key in the basket; and, a wire's length later, the sounder in the tent
fx.add(fade(wind(3.6, 1.0, 60, 470), 0.15, 0.5), 27.1, 0.042)
for j, (a, b) in enumerate(MORSE):
    if a < 29.6: g = 0.070 if a < 29.2 else 0.022; fx.add(snd(1.0, True, j), a, g, 0.1); fx.add(snd(0.6, False, j + 70), b, g * .55, 0.1)
    if 29.0 < a + 0.85 < 32.6: g = 0.022 if a + .85 < 30.5 else (0.075 if a + .85 < 32.2 else .026); fx.add(snd(1.0, True, j), a + .85, g, -0.05); fx.add(snd(0.6, False, j + 70), b + .85, g * .55, -0.05)
fx.add(shaped(whoosh(1.5, 1.0), [(0, .3), (.8, 1), (1.5, 0)]), 29.9, 0.045); fx.add(shaped(wind(2.2, 1.0, 62, 900), [(0, .2), (1.4, 1), (2.0, 0), (2.2, 0)]), 29.2, 0.060); fx.add(fade(murmur(1.9, 1.0, 63, 8), 0.4, 0.2), 30.5, 0.020, 0.3); fx.add(pen(0.6, 1.0, 64), 31.6, 0.020, 0.2)
# 16. the general's table
[fx.add(boot(1.0, 66 + j), 32.25 + 0.2 * j, 0.030, 0.3) for j in range(3)]; fx.add(paper(1.0, 0.3), 32.75, 0.036, 0.2); fx.add(shaped(scrape(0.6, 1.0, 69), [(0, .3), (.3, 1), (.6, 0)]), 32.98, 0.034); fx.add(tap(1.0), 33.58, 0.050); fx.add(fade(murmur(1.8, 1.0, 70, 8), 0.2, 0.2), 32.2, 0.020); fx.add(shaped(flap(1.2, 1.0, 9), [(0, .3), (.6, 1), (1.2, .2)]), 32.4, 0.010, -0.4); fx.add(blast(1.0, 71, 1.5), 33.4, 0.018, 0.5)
# 17. guns in the smoke, then up above it
for a, g, p in ((34.16, .120, .2), (34.62, .062, .4), (35.3, .085, .1)): fx.add(blast(1.0, int(a * 10), 2.6), a, g, p); fx.add(shaped(rumble(1.8, 1.0, int(a * 7), 220), [(0, 1), (1.8, .1)]), a + .05, g * .35, -p)
[fx.add(click(1.0, 0.03, 500, 4200), 34.1 + 0.13 * j + 0.09 * hsh(j, 5), 0.026 * (0.5 + hsh(j, 6)), -0.6 + 1.2 * hsh(j, 7)) for j in range(15)]; fx.add(fade(crowd(1.5, 1.0, 74, 0.95), 0.1, 0.4), 34.05, 0.020); fx.add(fade(rustle(1.4, 1.0, 60, 900, 5200, 75), 0.1, 0.4), 34.0, 0.014, -0.3); fx.add(shaped(wind(1.7, 1.0, 76, 640), [(0, 0), (1, 1), (1.7, .5)]), 34.95, 0.085)
# 18. three pins
fx.add(fade(paper(1.0, 0.4), 0.02, 0.15), 36.36, 0.045)
for a, p in ((36.62, .25), (37.34, 0), (38.06, -.25)): fx.add(swish(1.0, 0.2, 5), a - .02, 0.028, p); fx.add(thud(1.0, 78, 230), a + .20, 0.075, p); fx.add(tap(1.0), a + .20, 0.050, p); fx.add(shaped(silkf(0.6, 1.0, 79), [(0, 0), (.2, 1), (.6, 0)]), a + .22, 0.016, p)
# 19. the river
fx.add(fade(waves(2.75, 1.0, 1.7, 80), 0.15, 0.15), 39.3, 0.070); [fx.add(chuff(1.0, 82 + j), 39.4 + 0.42 * j, 0.034, -0.5) for j in range(6)]; [fx.add(squelch(0.3, 1.0), 39.52 + 0.42 * j, 0.020, -0.5) for j in range(6)]; fx.add(whistle(0.6, 1.0, (330, 415, 494)), 40.2, 0.018, -0.6); fx.add(rope(0.9, 1.0, 56, 88), 39.8, 0.030, 0.1); [fx.add(gull(1.0, 0.45), a, 0.014, p) for a, p in ((39.6, .5), (41.0, -.4), (41.6, .3))]; fx.add(fade(crickets(2.6, 1.0, 89), 0.3, 0.2), 39.35, 0.008, 0.4)
# 20-21. spring 1863: the gas goes out of it
fx.add(fade(wind(4.3, 1.0, 90, 380), 0.3, 0.3), 42.0, 0.052); fx.add(shaped(silkf(4.1, 1.0, 91), [(0, .3), (2, .7), (3.2, 1), (4.1, .2)]), 42.0, 0.050, 0.1); fx.add(shaped(hiss(2.1, 1.0), [(0, .8), (1.2, .6), (2.1, 0)]), 44.0, 0.026, 0.2); fx.add(rope(0.9, 1.0, 50, 92), 42.6, 0.020, 0.4); fx.add(shaped(silkf(0.9, 1.0, 93), [(0, 0), (.3, 1), (.9, 0)]), 45.25, 0.060); [fx.add(hoof(1.0, 94 + j, 170), a, 0.016, 0.6) for j, a in enumerate((44.7, 45.4, 45.55))]
# 22. above the clouds; forty-six years pass in a breath
fx.add(shaped(wind(2.8, 1.0, 96, 520), [(0, .5), (.8, 1), (2.8, .6)]), 46.1, 0.070); fx.add(rev_cymbal(0.7, 1.0), 46.32, 0.040); fx.add(whoosh(0.7, 1.0), 46.78, 0.075); fx.add(shaped(aero(2.1, 1.0, 97), [(0, .10), (.6, .22), (1.35, .6), (1.75, 1), (1.95, .6), (2.1, .1)]), 46.95, 0.105, 0.1); fx.add(gull(1.0, 0.4), 46.5, 0.010, -0.5)
# 23-24. the evening fire, and three balloons
fx.add(fade(crackle(4.4, 1.0, 20, 99), 0.15, 1.2), 48.85, 0.036, 0.2); fx.add(fade(fire(3.6, 1.0, 100), 0.2, 1.2), 48.85, 0.022, 0.2); fx.add(fade(crickets(6.2, 1.0, 101), 0.4, 1.4), 48.9, 0.010, -0.4); fx.add(fade(murmur(5.4, 1.0, 102, 9), 0.3, 1.5), 48.9, 0.016); fx.add(fade(cheer(2.6, 1.0, 157), 0.3, 1.2), 52.45, 0.032); fx.add(shaped(wind(4.6, 1.0, 104, 430), [(0, .2), (2.4, .9), (4.6, .3)]), 50.6, 0.046); [fx.add(rope(0.8, 1.0, 60, 105 + j), a, 0.022, p) for j, (a, p) in enumerate(((49.4, -.4), (51.4, .4)))]; [fx.add(gull(1.0, 0.45), a, 0.010, p) for a, p in ((51.3, -.5), (53.4, .4))]
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.0), (34.0, 1.0), (34.12, .5), (36.1, .5), (36.5, 1.0), (55.2, 1.0)]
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
# 1. a held breath over the whole country
put(tremolo(['G4', 'D5', 'A5'], 2.4, 0.13, 8, 4600, 0.1, 0.05), 0.0); st(['G2', 'D3', 'A#3'], 0.0, 2.3, 0.25, 0.08, 0.12, 1100); ost(0.12, 2.46, ['G2', 'G2', 'D#2', 'F2'], 0.18, 0.22, 0.9, (0, 7, 12, 7), 1500); ff([('D4', 0, 1), ('G4', 1, 1), ('A4', 2, .5), ('A#4', 2.5, .5), ('D5', 3, 2.4)], 0.12, 0.10, 0.36); put(riser(1.1, 0.13, 300, 5600), 1.4); [put(timp(hz(q), v), a) for a, q, v in ((0.02, 'G2', .42), (1.62, 'D2', .3), (1.98, 'D2', .38), (2.22, 'D2', .46))]
# 2. up she goes: the tune, marching
put(boom(2.0, 0.42, 55, 32), 2.5); put(cymbal(0.14, 2.2), 2.5); hn(RISE[:6], 2.5, 0.30, 0.355); ff(RISE[:6], 2.5, 0.085, 0.355); drums(2.5, 4.5, 0.1775, 0.24)
st(['G2', 'D3', 'B3', 'G4'], 2.5, 0.95, 0.31, 0.05, 0.15, 2400); st(['C3', 'G3', 'E4'], 3.55, 0.45, 0.28, 0.05, 0.1, 2400); st(['D3', 'A3', 'F#4'], 4.05, 0.42, 0.29, 0.05, 0.1, 2400); [put(timp(hz(q), .4), a) for a, q in ((2.5, 'G2'), (3.55, 'C3'), (4.05, 'D2'))]
# 3. through the glass: the same three notes, gone cold
put(tremolo(['A#4', 'D5', 'D#5'], 1.85, 0.15, 11, 3400, 0.08, 0.1), 4.56); [put(pizz(hz(q), 0.30), 4.62 + 0.225 * j, 1.0, 0.12 * (-1) ** j) for j, q in enumerate(['G2', 'D3', 'A#2', 'D3', 'G2', 'D#3', 'F#2', 'D3'])]; st(['G2', 'D#3'], 4.55, 1.8, 0.17, 0.2, 0.15, 900); ff([('D4', 0, .5), ('G4', .6, .5), ('F#4', 1.2, 1.5)], 5.0, 0.055, 0.5, -0.2)
# 4-5. Washington: fife, fiddle and drum
B4 = 0.27; ff([('G4', 0, .9), ('B4', 1, .9), ('D5', 2, 1.3), ('E5', 3.5, .5), ('D5', 4, .9), ('B4', 5, .9), ('A4', 6, .9), ('B4', 7, .5), ('C5', 7.5, .5), ('D5', 8, .9), ('G4', 9, .9), ('A4', 10, .9), ('B4', 11, 1.2)], 6.5, 0.095, B4); fd([('B4', 0, .9), ('G4', 1, .9), ('G4', 2, 1.8), ('G4', 4, .9), ('G4', 5, .9), ('F#4', 6, 1.8), ('G4', 8, .9), ('E4', 9, .9), ('F#4', 10, .9), ('G4', 11, 1.2)], 6.5, 0.075, B4, -0.2)
[put(pizz(hz(q), 0.34), 6.5 + B4 * j) for j, q in enumerate(['G2', 'D3', 'G2', 'D3', 'E2', 'B2', 'D2', 'A2', 'G2', 'C3', 'D3', 'G2'])]; [put(tabor(0.17 * (1 if j % 2 == 0 else .5), j % 2 == 1, j), 6.5 + B4 * j, 1.0, 0.3) for j in range(12)]; st(['G3', 'B3', 'D4'], 6.5, 1.0, 0.13, 0.1, 0.2, 1800); st(['E3', 'B3', 'G4'], 7.58, 0.95, 0.13, 0.1, 0.2, 1800); st(['G3', 'D4', 'B4'], 8.66, 1.0, 0.16, 0.1, 0.2, 2000)
# 6. the President's office
pn([('C3', 0, .9), ('E4', 0, .7), ('G4', 1, .7), ('C5', 2, .8), ('G2', 3, .8), ('B4', 3, .7), ('D5', 4, .8), ('A2', 5, .8), ('C5', 5, .7), ('E5', 6, .8)], 9.86, 0.27, 0.345); st(['C3', 'G3', 'E4'], 9.82, 0.95, 0.19, 0.25, 0.25, 1500); st(['G2', 'D3', 'B3'], 10.88, 0.65, 0.19, 0.2, 0.2, 1500); st(['A2', 'E3', 'C4'], 11.58, 0.55, 0.20, 0.15, 0.2, 1600); hn([('G3', 0, 2), ('C4', 2, 1.4), ('B3', 3.4, 1.4)], 10.0, 0.13, 0.40)
# 7. the telegram
[put(celesta(hz(q), 1.6, 0.20), 12.16 + 0.12 * j, 1.0, 0.5 * np.sin(j)) for j, q in enumerate(['D5', 'D5', 'G5', 'A5', 'B5', 'D6'])]; st(['D3', 'A3', 'F#4', 'D5'], 12.15, 1.25, 0.21, 0.12, 0.2, 2000); [put(pizz(hz(q), 0.22), 12.2 + 0.12 * j, 1.0, 0.2) for j, q in enumerate(['D3', 'D3', 'D3', 'A3', 'D3', 'D3', 'D3', 'A3', 'F#3', 'D3'])]
# 8. the hill in the way
ost(13.5, 14.32, ['G2', 'D#2'], 0.137, 0.27, 0.2, (0, 0, 12, 1), 1500); put(brass(['G2', 'D3', 'A#3'], 0.7, 0.26, 0.05, 0.3, 1300), 13.52); hrp(['D3', 'G3', 'B3', 'D4', 'G4', 'B4', 'D5'], 14.34, 0.075, 0.2); st(['G2', 'D3', 'B3', 'G4', 'D5'], 14.42, 0.72, 0.27, 0.12, 0.15, 2400)
# 9. chief aeronaut: a small ceremony for horns
hn([('D4', 0, 1), ('G4', 1, 1), ('A4', 2, .5), ('B4', 2.5, .5), ('D5', 3, 1.8)], 15.25, 0.25, 0.40); hn([('B3', 0, 1), ('D4', 1, 1), ('F#4', 2, 1), ('G4', 3, 1.8)], 15.25, 0.18, 0.40, 0.2); st(['G2', 'D3', 'B3'], 15.22, 0.75, 0.22, 0.1, 0.15, 1800); st(['D3', 'A3', 'F#4'], 16.02, 0.4, 0.22, 0.08, 0.1, 1800); st(['E3', 'B3', 'G4'], 16.45, 0.9, 0.24, 0.08, 0.15, 1900); [put(timp(hz(q), .26), a) for a, q in ((15.25, 'G2'), (16.05, 'D2'), (16.45, 'E2'))]
# 10. filling
ost(17.4, 19.3, ['C2', 'C2', 'D2', 'D2'], 0.158, 0.28, 0.9, (0, 7, 12, 7), 1800); st(['C3', 'G3', 'E4'], 17.4, 0.9, 0.20, 0.2, 0.15, 1900); st(['D3', 'A3', 'C4', 'F#4'], 18.35, 0.95, 0.27, 0.15, 0.05, 2300); put(swell_cym(1.0, 0.13), 18.33); put(riser(1.2, 0.12, 300, 5600), 18.12); drums(17.4, 19.3, 0.158, 0.17, (1, .3, .45, .3, .7, .4, .55, .5)); hn([('G4', 0, 1), ('A4', 1, 1), ('C5', 2, 1), ('D5', 3, 1.6)], 17.55, 0.19, 0.40)
# 11. the ground falls away: everything opens
put(boom(3.0, 0.50, 55, 30), 19.36); put(cymbal(0.17, 3.0), 19.36); hrp(['G2', 'D3', 'G3', 'B3', 'D4', 'G4', 'B4', 'D5', 'G5', 'B5', 'D6'], 19.36, 0.075, 0.22, 2.0); hrp(['C3', 'G3', 'C4', 'E4', 'G4', 'C5', 'E5', 'G5'], 20.95, 0.085, 0.18, 1.8)
for a, d, c in ((19.36, 0.82, ['G2', 'D3', 'B3', 'G4', 'D5']), (20.16, 0.80, ['E2', 'B2', 'G3', 'E4', 'B4']), (20.95, 0.80, ['C2', 'G2', 'E3', 'C4', 'G4', 'E5']), (21.74, 0.80, ['D2', 'A2', 'F#3', 'D4', 'A4'])): st(c, a, d, 0.36, 0.07, 0.25, 2700)
hn(RISE, 19.36, 0.33, 0.395); low(['G3', 'B3', 'D4'], 19.4, 1.4, 0.18, 'a', 0.15, 0.4); low(['G3', 'C4', 'E4'], 20.95, 1.5, 0.19, 'a', 0.15, 0.4); [put(timp(hz(q), .42), a) for a, q in ((19.36, 'G2'), (20.16, 'E2'), (20.95, 'C3'), (21.74, 'D2'))]
# 12. what is moving down there
ost(22.6, 24.7, ['G2', 'G2', 'D#2', 'D2'], 0.135, 0.27, 0.2, (0, 0, 12, 7), 1500); hn([('G4', 0, 1), ('A#4', 1, 1), ('A4', 2, 1), ('D4', 3, 1.6)], 22.72, 0.22, 0.42); put(tremolo(['D4', 'G4', 'A#4'], 2.0, 0.16, 11, 2600, 0.2, 0.2), 22.6); [put(field(0.22 * (1 if j % 4 == 0 else .55)), 22.62 + 0.27 * j, 1.0, 0.2) for j in range(8)]; put(timp(hz('G2'), .4), 22.58)
# 13. even crazier: on tiptoe, and stop
[put(pizz(hz(q), 0.34), 24.85 + 0.21 * j, 1.0, 0.12 * (-1) ** j) for j, q in enumerate(['G2', 'D3', 'B2', 'D3', 'C3', 'E3', 'C#3', 'E3', 'D3'])]; ff([('D4', 0, .5), ('G4', .5, .5), ('B4', 1, .5), ('A4', 2, .5), ('C#5', 2.5, .5), ('D5', 3, 1.0)], 25.05, 0.075, 0.42); [put(woodblock(0.10, 1100 if j % 2 else 860), 24.85 + 0.42 * j, 1.0, 0.35) for j in range(5)]; put(glock(hz('D6'), 1.2, 0.12), 26.76)
# 14. the key: one note, sent
U = 0.116
for j in range(18): put(pizz(hz(['G3', 'G3', 'D3', 'G3', 'B3', 'G3'][j % 6]), 0.19 + 0.05 * (j % 6 == 0)), 27.12 + U * j, 1.0, 0.25 * (-1) ** j)
st(['G2', 'D3', 'B3'], 27.12, 1.0, 0.17, 0.2, 0.2, 1500); st(['E3', 'B3', 'G4'], 28.16, 1.0, 0.19, 0.15, 0.2, 1700); cel([('D6', 0, .8), ('B5', 3, .7), ('G5', 6, .7), ('A5', 9, .7), ('B5', 12, .8), ('D6', 15, .8)], 27.12, 0.17, U, 0.3)
# 15. and down the wire it runs
for j in range(26): put(celesta(hz(['G6', 'D6', 'B5', 'G5', 'E6', 'B5', 'G5', 'E5', 'C6', 'G5', 'E5', 'C5', 'D6', 'A5', 'F#5', 'D5'][min(15, int(j * 16 / 26))]), 1.0, 0.125), 29.22 + 0.075 * j, 1.0, 0.7 * np.cos(j * 0.4))
ost(29.2, 32.1, ['C3', 'C3', 'D3', 'D3', 'G2', 'G2'], 0.145, 0.22, 0.2, (0, 7, 12, 7), 1900); st(['C3', 'G3', 'E4', 'C5'], 29.2, 0.95, 0.24, 0.08, 0.2, 2200); st(['D3', 'A3', 'F#4', 'D5'], 30.17, 0.95, 0.24, 0.08, 0.2, 2200); st(['G2', 'D3', 'B3', 'G4'], 31.13, 0.95, 0.24, 0.08, 0.25, 2000); hn([('G4', 0, 1), ('A4', 1, 1), ('B4', 2, 1), ('D5', 3, 1.8)], 30.2, 0.18, 0.44)
# 16. news on the general's table
drums(32.2, 34.0, 0.15, 0.15); st(['G2', 'D3', 'G3'], 32.2, 0.85, 0.21, 0.08, 0.15, 1400); st(['D#3', 'A#3', 'G4'], 33.1, 0.85, 0.23, 0.08, 0.1, 1600); hn([('D4', 0, 1), ('G4', 1, 1), ('A4', 2, .5), ('A#4', 2.5, 1.6)], 32.3, 0.20, 0.38); [put(pizz(hz(q), 0.28), 32.2 + 0.3 * j) for j, q in enumerate(['G2', 'D3', 'G2', 'D#3', 'A#2', 'D#3'])]
# 17. blind in the smoke, and then above it
put(brass(['G1', 'G2', 'D3', 'G#3'], 0.8, 0.44, 0.02, 0.4, 2100), 34.02); put(tremolo(['D4', 'G#4', 'C5'], 1.05, 0.21, 13, 3000, 0.05, 0.15), 34.02); ost(34.02, 35.0, ['G2', 'G#2'], 0.122, 0.33, 0.1, (0, 0, 12, 1), 1800); [put(timp(hz(q), v), a) for a, q, v in ((34.02, 'G2', .6), (34.62, 'G2', .42), (34.84, 'G#2', .42))]
hrp(['C3', 'G3', 'C4', 'E4', 'G4', 'C5', 'E5', 'G5'], 35.12, 0.08, 0.2); st(['C3', 'G3', 'E4', 'C5'], 35.08, 0.6, 0.27, 0.15, 0.15, 2300); st(['D3', 'A3', 'F#4', 'D5'], 35.7, 0.6, 0.30, 0.08, 0.1, 2500); hn([('E4', 0, .8), ('G4', .8, .8), ('A4', 1.6, .6), ('D5', 2.2, 1.2)], 35.1, 0.27, 0.36); put(swell_cym(0.9, 0.11), 35.45)
# 18. three campaigns, three pins
drums(36.36, 39.2, 0.18, 0.21); ff([('G4', 0, .9), ('B4', 1, .9), ('D5', 2, 1.4), ('C5', 4, .9), ('E5', 5, .9), ('D5', 6, 1.4)], 36.5, 0.08, 0.36)
for a, q, c in ((36.36, 'G2', ['G2', 'D3', 'B3', 'G4']), (37.08, 'C3', ['C3', 'G3', 'E4']), (37.8, 'D2', ['D3', 'A3', 'F#4']), (38.52, 'E2', ['E3', 'B3', 'G4'])): st(c, a, 0.6, 0.25, 0.05, 0.14, 2200); put(timp(hz(q), .3), a)
for a, q in ((36.82, 'G3'), (37.54, 'C4'), (38.26, 'D4')): put(brass([q, hz(q) * 1.5], 0.4, 0.26, 0.015, 0.25, 2400), a)
# 19. a slow song on the river
fd([('B4', 0, 1), ('D5', 1, 1.5), ('E5', 2.5, .5), ('D5', 3, 1), ('B4', 4, 1), ('A4', 5, 1.8)], 39.36, 0.115, 0.38, 0.1); st(['E3', 'B3', 'G4'], 39.3, 0.85, 0.21, 0.2, 0.25, 1700); st(['C3', 'G3', 'E4'], 40.2, 0.85, 0.21, 0.15, 0.25, 1700); st(['D3', 'A3', 'F#4'], 41.1, 0.9, 0.21, 0.15, 0.2, 1700); hrp(['E3', 'B3', 'E4', 'G4', 'B4', 'G4', 'C3', 'G3', 'C4', 'E4', 'G4', 'E4', 'D3', 'A3', 'D4', 'F#4', 'A4', 'F#4'], 39.34, 0.15, 0.15)
# 20-21. the tune runs out of air
st(['E3', 'B3', 'G4'], 42.02, 0.95, 0.19, 0.3, 0.3, 1300); st(['C3', 'G3', 'E4'], 43.0, 0.95, 0.19, 0.3, 0.3, 1300); pn([('E3', 0, .8), ('B4', 0, .7), ('G4', 1, .6), ('E4', 2, .6), ('C3', 2.6, .8), ('G4', 2.6, .7), ('E4', 3.6, .6), ('D4', 4.4, .6)], 42.1, 0.25, 0.37)
fd([('D5', 0, 1.1), ('B4', 1.1, 1.0), ('A4', 2.1, .5), ('G4', 2.6, 1.1), ('E4', 3.7, 1.5)], 44.02, 0.105, 0.41, -0.1); st(['A2', 'E3', 'C4'], 44.0, 1.0, 0.18, 0.3, 0.35, 1100); st(['C3', 'G3', 'E4'], 45.05, 1.0, 0.18, 0.3, 0.3, 1100); put(timp(hz('A2') / 2, 0.16), 45.3)
# 22. above the clouds: one long breath, and the century turns
put(pad(['C3', 'G3', 'D4', 'E4'], 1.0, 0.22, 0.25, 0.3), 46.15); put(tremolo(['G5', 'B5', 'D6'], 0.95, 0.09, 9, 6000, 0.3, 0.1), 46.15); put(swell_cym(0.7, 0.12), 46.3); hrp(['C4', 'E4', 'G4', 'B4', 'D5', 'E5', 'G5', 'B5'], 46.4, 0.075, 0.17)
put(cymbal(0.12, 2.4), 47.0); put(boom(1.8, 0.34, 55, 34), 47.0); st(['C3', 'G3', 'E4', 'C5'], 47.0, 0.85, 0.32, 0.05, 0.15, 2600); st(['D3', 'A3', 'F#4', 'D5'], 47.9, 0.9, 0.33, 0.05, 0.2, 2600); hn([('G4', 0, 1), ('C5', 1, .5), ('D5', 1.5, .5), ('E5', 2, 1.2), ('D5', 3.4, 1.3)], 47.02, 0.29, 0.38); ost(47.0, 48.8, ['C2', 'C2', 'D2', 'D2'], 0.15, 0.28, 0.0, (0, 7, 12, 7), 1900)
# 23. by the fire
fd([('B4', 0, .9), ('D5', 1, .9), ('E5', 2, .5), ('D5', 2.5, .5), ('B4', 3, .9), ('A4', 4, 1.0)], 48.92, 0.10, 0.36, 0.2); pn([('G2', 0, .9), ('D4', .5, .6), ('B3', 1, .6), ('E3', 2.5, .8), ('B3', 3, .6), ('G4', 3.5, .6)], 48.9, 0.25, 0.36); st(['G2', 'D3', 'B3'], 48.88, 0.9, 0.18, 0.15, 0.2, 1500); st(['E3', 'B3', 'G4'], 49.8, 0.9, 0.20, 0.15, 0.15, 1700); put(swell_cym(0.8, 0.09), 49.95)
# 24. the whole tune, and home
put(boom(2.4, 0.36, 54, 31), 50.76); hn(RISE[:7], 50.76, 0.30, 0.33); ff(RISE[:7], 50.76, 0.075, 0.33); drums(50.76, 52.6, 0.165, 0.15); hrp(['G2', 'D3', 'G3', 'B3', 'D4', 'G4', 'B4', 'D5'], 50.76, 0.07, 0.2)
for a, d, c in ((50.76, .62, ['G2', 'D3', 'B3', 'G4']), (51.38, .62, ['C3', 'G3', 'E4', 'C5']), (52.0, .64, ['D3', 'A3', 'F#4', 'D5']), (52.68, 2.1, ['G1', 'G2', 'D3', 'G3', 'B3', 'D4', 'G4'])): st(c, a, d, 0.31 if a < 52.6 else 0.36, 0.06, 0.14 if a < 52.6 else 0.5, 2500); put(timp(hz(c[0]) * (2 if c[0] == 'G1' else 1), .34), a)
put(cymbal(0.08, 2.4), 52.68); hn([('G4', 0, 1), ('B4', 1, 1), ('D5', 2, 3)], 52.7, 0.24, 0.38); low(['G3', 'B3', 'D4', 'G4'], 52.72, 1.7, 0.18, 'a', 0.15, 0.7); cel([('G5', 0, .9), ('B5', 1, .8), ('D6', 2, .8), ('G6', 3, .8)], 52.95, 0.20, 0.30, 0.3); ff([('G4', 0, .9), ('A4', 1, .5), ('B4', 1.5, .5), ('D5', 2, 3.2)], 53.1, 0.05, 0.32)
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.0), (27.0, 1.0), (27.3, 1.2), (29.1, 1.2), (29.4, 1.0), (39.2, 1.0), (39.5, 1.4), (41.9, 1.4), (42.2, 1.15), (43.9, 1.2), (44.2, 1.9), (46.0, 1.8), (46.2, 1.1), (55.2, 1.0)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
OUT = [(-0.3, 9.8, 1), (13.5, 15.2, .5), (17.4, 36.35, 1), (39.3, 55.2, .9)]; bed(air(70, 650), OUT, 0.0060, -0.35); bed(air(90, 1400), OUT, 0.0042, 0.35)   # open air
HIGHA = [(-0.3, 2.5, 1), (20.2, 29.9, 1), (35.6, 36.4, .8), (46.1, 48.85, 1)]; bed(air(180, 1100), HIGHA, 0.0060, 0.0)   # wind aloft
CAMPA = [(2.45, 4.6, 1), (17.35, 20.0, 1), (30.6, 34.0, 1), (42.0, 46.15, .5), (48.8, 54.6, .8)]; bed(air(220, 900), CAMPA, 0.0030, 0.25)
SEA = [(39.25, 42.05, 1)]; bed(air(200, 1900), SEA, 0.0050, 0.2)
INS = [(9.75, 13.55, 1), (15.15, 17.45, 1), (36.3, 39.35, 1)]; bed(air(60, 420), INS, 0.0050, 0.1)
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


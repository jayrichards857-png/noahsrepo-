# ================= THE CITY UNDER THE BASEMENT: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original. A long-necked lute, a breathy end-blown flute, a goatskin frame drum, low strings and voices. It starts on one held
# note in a cellar, opens as the lamps come on, walks through the village, goes hollow in the passage, steps down a level at a time, holds
# a sung chord for the church, turns to drums for the rolling door, widens for the people who lived there, and settles in the last frame.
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

def brk(vel=1.0, seed=5):   # a sledgehammer into soft stone
    r = np.random.default_rng(seed); n = int(0.7 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(62 * (1 + 1.4 * np.exp(-t * 34))) / SR) * np.exp(-t * 10) + 0.55 * filt(r.standard_normal(n), 180, 2600) * np.exp(-t * 26) + 0.25 * filt(r.standard_normal(n), 2000, 7000) * np.exp(-t * 60)) * np.minimum(1, t / 0.0008)
def block(vel=1.0, seed=5):   # one tuff block landing, with a small bounce
    r = np.random.default_rng(seed); n = int(0.4 * SR); t = tt(n); f = r.uniform(85, 150); h = lambda q, g: g * (np.sin(2 * np.pi * f * q) * np.exp(-q * 26) + 0.6 * filt(r.standard_normal(n), 250, 2200) * np.exp(-q * 48)) * (q >= 0); return vel * norm(h(t, 1.0) + h(np.maximum(t - 0.11, 0), 0.3) * (t > 0.11))
def crumbs(d, vel=1.0, seed=5, rate=60):   # grit and pebbles trickling
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n)
    for _ in range(int(rate * d)):
        m = int(r.uniform(0.006, 0.025) * SR); i = int((r.random() ** 1.6) * (n - m)); x[i:i + m] += r.uniform(0.2, 1) * filt(r.standard_normal(m), 900, 5200) * np.exp(-tt(m) * 260)
    return vel * norm(x)
def pickhit(vel=1.0, seed=2):   # a steel pick on stone: a short bright ring over a dull knock
    r = np.random.default_rng(seed); n = int(0.35 * SR); t = tt(n); return vel * norm(0.6 * np.sin(2 * np.pi * 2350 * t) * np.exp(-t * 40) + 0.35 * np.sin(2 * np.pi * 3710 * t) * np.exp(-t * 55) + np.sin(2 * np.pi * 150 * t) * np.exp(-t * 36) + 0.7 * filt(r.standard_normal(n), 500, 4500) * np.exp(-t * 60))
def wick(vel=1.0, seed=3):   # an oil lamp catching: a soft puff
    r = np.random.default_rng(seed); n = int(0.4 * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 140, 900) * np.minimum(1, t / 0.03) * np.exp(-t * 11))
def roll(d, vel=1.0, seed=6):   # half a ton of stone rolling in its groove
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); g = 0.55 + 0.45 * np.abs(filt(r.standard_normal(n), 5, 22)) / 0.03; return vel * norm(filt(r.standard_normal(n), 32, 170) * 1.6 + filt(r.standard_normal(n), 150, 1100) * 0.5 * np.clip(g, 0, 2.4)) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.7
def hen(vel=1.0, seed=1):
    r = np.random.default_rng(seed); n = int(0.75 * SR); x = np.zeros(n); at = 0.0
    for j in range(4):
        L = 0.09 if j < 3 else 0.24; m = int(L * SR); u = tt(m) / L; f = r.uniform(480, 560) * (1 + (0.5 if j == 3 else 0.12) * np.sin(np.pi * u)); ph = np.cumsum(f) / SR; i = int(at * SR); x[i:i + m] += (filt(2 * (ph % 1) - 1, 700, 2400, 2)) * np.sin(np.pi * u) ** 0.8; at += L + r.uniform(0.04, 0.07)
    return vel * norm(x)
def bleat(vel=1.0, seed=1):   # a goat somewhere down there
    r = np.random.default_rng(seed); n = int(0.6 * SR); t = tt(n); f = 330 * (1 - 0.15 * t / 0.6) * (1 + 0.05 * np.sin(2 * np.pi * 11 * t)); s = 2 * ((np.cumsum(f) / SR) % 1) - 1; return vel * norm((filt(s, 600, 1000, 2) + 0.6 * filt(s, 1600, 2300, 2)) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * t))) * seg(n, 0.05, 0.2)
def drip(vel=1.0, f=900):
    n = int(0.3 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * t / 0.3)) / SR) * np.exp(-t * 22)) * np.minimum(1, t / 0.002)
def simmer(d, vel=1.0, seed=5):
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n)
    for _ in range(int(d * 26)):
        m = int(r.uniform(0.02, 0.05) * SR); i = r.integers(0, n - m); u = tt(m); f = r.uniform(180, 520); x[i:i + m] += r.uniform(0.3, 1) * np.sin(2 * np.pi * np.cumsum(f * (1 + 6 * u)) / SR) * np.sin(np.pi * u / u[-1])
    return vel * norm(x)
def bang(vel=1.0, seed=2):   # a fist and shoulder against a stone that will not move, heard from the corridor
    r = np.random.default_rng(seed); n = int(0.5 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(58 * (1 + 0.7 * np.exp(-t * 40))) / SR) * np.exp(-t * 13) + 0.5 * filt(r.standard_normal(n), 120, 900) * np.exp(-t * 32))
# 1. hook: two blows, and the wall comes down
fx.add(swish(1.0, 0.24, 3), 0.27, 0.05, 0.2); fx.add(brk(1.0, 5), 0.46, 0.24); fx.add(crumbs(0.6, 1.0, 6), 0.48, 0.05, -0.2); [fx.add(block(1.0, 10 + j), 0.74 + 0.10 * j, 0.09, -0.3 + 0.3 * j) for j in range(2)]
fx.add(swish(1.0, 0.24, 4), 0.98, 0.055, 0.1); fx.add(brk(1.0, 8), 1.16, 0.26)
for j in range(12): fx.add(block(1.0, 20 + j), 1.38 + 0.062 * j + 0.05 * hsh(j, 4), 0.07 + 0.06 * hsh(j, 5), -0.6 + 1.2 * hsh(j, 6))
fx.add(crumbs(1.3, 1.0, 7, 90), 1.3, 0.06)
# 2. reveal: lamps come on, one level after another
for j in range(9): fx.add(wick(1.0, 30 + j), 2.76 + 0.195 * j, 0.075, -0.5 + 1.0 * hsh(j, 8))
fx.add(fade(murmur(1.6, 1.0, 5, 12), 0.7, 0.5), 3.6, 0.030); fx.add(fade(wind(1.2, 1.0, 4, 420), 0.4, 0.4), 2.6, 0.02)
# 3. the village, 1963
fx.add(fade(murmur(2.9, 1.0, 9, 9), 0.25, 0.35), 5.2, 0.030, -0.2); fx.add(hen(1.0, 2), 5.42, 0.030, 0.45); fx.add(hen(1.0, 5), 7.36, 0.018, 0.4); fx.add(lark(1.0, 1.2, 4), 6.2, 0.010, -0.5); fx.add(fade(wind(2.9, 1.0, 12, 500), 0.4, 0.4), 5.2, 0.012); steps(5.5, 6, 0.46, 0.022, -0.3, lambda v, s: footstep(v), 3)
# 4. renovating: three blows of the pick
for h in (8.42, 8.92, 9.38): fx.add(swish(1.0, 0.18, int(h * 9)), h - 0.17, 0.028); fx.add(pickhit(1.0, int(h * 10)), h, 0.13, -0.1); fx.add(crumbs(0.35, 1.0, int(h * 7)), h + 0.02, 0.04, -0.2)
[fx.add(block(1.0, 50 + j), a, 0.085, -0.2 + 0.2 * j) for j, a in enumerate((9.56, 9.72, 9.98))]
# 5. through the gap
[fx.add(block(1.0, 60 + j), 11.14 + 0.13 * j, 0.09, -0.25 + 0.2 * j) for j in range(4)]; fx.add(crumbs(0.8, 1.0, 14), 11.16, 0.045); fx.add(fade(wind(2.2, 1.0, 21, 260), 0.5, 0.6), 10.2, 0.035); fx.add(drip(1.0, 820), 10.72, 0.022, 0.5); fx.add(drip(1.0, 980), 12.1, 0.018, -0.5)
fx.add(creak(0.22, 1.0, 420, 4), 10.4, 0.012, 0.2)
# 6. narrator in the cellar
steps(12.5, 2, 0.42, 0.04, 0.2, lambda v, s: footstep(v), 7); fx.add(drip(1.0, 900), 13.7, 0.012, -0.6)
# 7. map
fx.add(fade(paper(0.9, 0.35), 0.02, 0.1), 14.76, 0.05); fx.add(swish(1.0, 0.2, 6), 15.27, 0.03); fx.add(tap(1.0), 15.46, 0.12); fx.add(bell(hz('A5'), 1.1, 1.0), 15.48, 0.016)
# 8. going down
fx.add(fade(wind(4.4, 1.0, 24, 230), 0.6, 0.6), 16.3, 0.035)
for j, a in enumerate((17.05, 17.62, 18.2, 18.78, 19.32, 19.86)): fx.add(swish(1.0, 0.34, 40 + j), a - 0.17, 0.022, 0.4 * (-1) ** j)
fx.add(bleat(1.0, 3), 16.98, 0.020, -0.4); fx.add(fade(murmur(3.0, 1.0, 14, 14), 0.8, 0.6), 17.6, 0.034); fx.add(fade(crackle(2.0, 1.0, 18, 5), 0.4, 0.4), 18.6, 0.014)
# 9-13. the rooms
steps(20.82, 5, 0.31, 0.055, 0.0, lambda v, s: footstep(v), 9); steps(20.95, 5, 0.31, 0.022, 0.2, lambda v, s: footstep(v), 11); fx.add(creak(0.2, 1.0, 520, 7), 21.3, 0.010, -0.5)
fx.add(fade(crackle(0.86, 1.0, 34, 6), 0.05, 0.08), 22.22, 0.055); fx.add(fade(simmer(0.86, 1.0, 6), 0.05, 0.08), 22.22, 0.030); [fx.add(tap(1.0), a, 0.022, -0.2) for a in (22.42, 22.86)]
fx.add(fade(rustle(0.5, 1.0, 60, 900, 5000, 5), 0.03, 0.1), 23.1, 0.030); fx.add(block(0.6, 77), 23.46, 0.035, -0.2); fx.add(tap(1.0), 23.72, 0.020, 0.3)
fx.add(creak(0.55, 1.0, 260, 8), 24.0, 0.030); fx.add(fade(wind(0.8, 1.0, 26, 200), 0.1, 0.15), 23.95, 0.035); fx.add(drip(1.0, 640), 24.3, 0.050); fx.add(drip(1.0, 760), 24.52, 0.032, 0.3)
fx.add(fade(murmur(2.1, 1.0, 18, 6), 0.3, 0.4), 24.6, 0.012); [fx.add(wick(1.0, 80 + j), 24.7 + 0.3 * j, 0.012, -0.3 + 0.3 * j) for j in range(3)]
# 14. the hall
fx.add(fade(murmur(2.4, 1.0, 22, 26), 0.25, 0.5), 26.6, 0.055); fx.add(fade(crowd(2.1, 1.0, 9), 0.4, 0.6), 26.7, 0.012); fx.add(hen(1.0, 8), 27.0, 0.022, -0.5); fx.add(bleat(1.0, 6), 28.02, 0.014, 0.5); steps(26.75, 5, 0.40, 0.040, 0.1, lambda v, s: footstep(v), 13); fx.add(clink(1.0, 5), 27.62, 0.008, 0.4)
# 15. the rolling door
fx.add(fade(crowd(2.4, 1.0, 12, 0.8), 0.7, 0.3), 29.0, 0.018, 0.4); fx.add(fade(jingle(1.0, 4), 0.01, 0.1), 29.4, 0.010, 0.4)
fx.add(roll(2.05, 1.0, 6), 29.48, 0.135); fx.add(scrape(1.9, 1.0, 6), 29.55, 0.045); fx.add(brk(1.0, 12), 31.5, 0.17); fx.add(boom(1.6, 1.0, 50, 30), 31.5, 0.10); fx.add(crumbs(0.7, 1.0, 16), 31.52, 0.05); steps(29.6, 5, 0.40, 0.035, -0.4, lambda v, s: footstep(v), 15)
# 16. shut out
for j, h in enumerate((32.42, 32.78, 33.14, 33.5)): fx.add(bang(1.0, 3 + j), h, 0.125); fx.add(jingle(1.0, 6 + j), h + 0.01, 0.016, 0.2); fx.add(crumbs(0.25, 1.0, 40 + j), h + 0.02, 0.02)
fx.add(fade(crackle(1.7, 1.0, 26, 9), 0.1, 0.2), 32.2, 0.030, 0.3); fx.add(fade(crowd(1.6, 1.0, 15, 0.7), 0.15, 0.3), 32.25, 0.014)
# 17. people living down there
fx.add(fade(murmur(4.2, 1.0, 31, 16), 0.5, 0.6), 33.8, 0.040); fx.add(fade(wind(4.2, 1.0, 33, 300), 0.6, 0.6), 33.8, 0.016); fx.add(fade(crackle(3.0, 1.0, 18, 11), 0.5, 0.5), 34.6, 0.018); fx.add(clink(1.0, 8), 35.3, 0.008, -0.3); [fx.add(tap(1.0), 37.0 + 0.24 * j, 0.012, -0.4) for j in range(3)]
# 18. above it all
fx.add(fade(murmur(3.6, 1.0, 35, 7), 0.3, 0.6), 37.9, 0.020, -0.3); fx.add(hen(1.0, 11), 38.14, 0.032, 0.5); fx.add(lark(1.0, 1.4, 9), 38.6, 0.009, -0.5); fx.add(swish(1.0, 0.9, 70), 39.6, 0.030); fx.add(fade(wind(3.6, 1.0, 40, 480), 0.4, 0.5), 37.9, 0.012)
# 19-20. home, and the lamps come on again
fx.add(clink(1.0, 12), 41.82, 0.012, -0.2); fx.add(fade(murmur(1.6, 1.0, 41, 3), 0.2, 0.5), 41.4, 0.016); fx.add(fade(crackle(1.8, 1.0, 14, 14), 0.2, 0.5), 41.4, 0.012, -0.4)
for j in range(9): fx.add(wick(1.0, 90 + j), 43.32 + 0.18 * j, 0.060, -0.5 + 1.0 * hsh(j, 18))
fx.add(fade(murmur(3.0, 1.0, 44, 14), 1.0, 1.4), 44.4, 0.022)
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.3), (47.6, 1.3)]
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

BT = 0.62   # one beat
def saz(f, dur=1.0, vel=0.2):   # a long-necked lute: two close-tuned steel courses, a wooden tick from the plectrum
    x = pluck(f, dur, 0.62, 0.9962); y = pluck(f * 1.0045, dur, 0.55, 0.9958); z = pluck(f * 2.001, dur, 0.5, 0.993); n = len(x); t = tt(n); k = 0.12 * filt(nz(n), 1200, 5000) * np.exp(-t * 180); return vel * norm(filt(x + 0.8 * y[:n] + 0.35 * z[:n], 110, 5200, 2) + k) * seg(n, 0.001, 0.2)
def ney(f, dur, vel=0.2, slide=0.94):   # a reed flute: more breath than tone at first, a slow vibrato, notes that lean in from below
    n = int((dur + 0.12) * SR); t = tt(n); fr = f * (1 - (1 - slide) * np.exp(-t / 0.06)) * (1 + 0.007 * np.sin(2 * np.pi * 4.8 * t) * np.clip((t - 0.25) / 0.4, 0, 1)); ph = 2 * np.pi * np.cumsum(fr) / SR
    x = np.sin(ph) + 0.42 * np.sin(2 * ph) + 0.20 * np.sin(3 * ph) + 0.07 * np.sin(4 * ph) + 0.30 * filt(nz(n), f * 0.9, f * 3.4, 2) * (0.6 + 1.4 * np.exp(-t * 14)); return vel * norm(x) * np.minimum(1, t / 0.07) * np.clip((dur + 0.12 - t) / 0.14, 0, 1)
def rim(vel=1.0, seed=2): r = np.random.default_rng(seed); n = int(0.12 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 410 * t) * np.exp(-t * 46) + 0.8 * filt(r.standard_normal(n), 1500, 6500) * np.exp(-t * 60))
def sz(seq, t0, vel=0.2, pan=-0.12, bt=BT, tr=1.0):
    for nm, b, d in seq: put(saz(hz(nm) * tr, d * bt + 0.7, vel), t0 + b * bt, 1.0, pan)
def ny(seq, t0, vel=0.16, pan=0.18, bt=BT):
    for nm, b, d in seq: put(ney(hz(nm), d * bt, vel), t0 + b * bt, 1.0, pan)
def drum(t0, t1, pat, vel=0.3, bt=BT):   # pat: 8 half-beats, D low, T rim, . rest
    j = 0
    while t0 + j * bt / 2 < t1 - 0.05:
        c = pat[j % len(pat)]; at = t0 + j * bt / 2
        if c == 'D': put(frame(vel, j), at)
        if c == 'T': put(rim(vel * 0.42, j), at, 1.0, 0.2)
        if c == 't': put(rim(vel * 0.2, j), at, 1.0, 0.25)
        j += 1
def ost(t0, t1, notes, vel=0.13, bt=BT, pan=-0.2):   # running lute figure in half-beats
    j = 0
    while t0 + j * bt / 2 < t1 - 0.05: put(saz(hz(notes[j % len(notes)]), 0.7, vel * (1.0 if j % 4 == 0 else 0.72)), t0 + j * bt / 2, 1.0, pan); j += 1
# 1. cellar: one low held note; the wall falls, a breath in
st(['D2', 'A2'], 0.0, 1.3, 0.22, 0.05, 0.3, 700); put(timp(hz('D2'), 0.5), 0.46); put(timp(hz('D2'), 0.62), 1.16); st(['D2', 'A2', 'D3'], 1.16, 1.6, 0.24, 0.1, 0.4, 900); put(riser(1.4, 0.16, 200, 3500), 1.32); [put(saz(hz(q), 1.0, 0.13), a, 1.0, p) for q, a, p in [('D3', 0.02, -.2), ('A3', 0.8, .1)]]
# 2. the city lights up: a note for every level, going down, while the strings open upward
for j, q in enumerate(['A5', 'G5', 'F#5', 'D5', 'C5', 'A4', 'G4', 'F#4', 'D4']): put(saz(hz(q), 1.4, 0.20 + 0.012 * j), 2.76 + 0.195 * j, 1.0, -0.4 + 0.1 * j)
st(['D2', 'A2', 'D3', 'F#3'], 2.72, 1.5, 0.30, 0.35, 0.3, 1500); st(['D2', 'A2', 'D3', 'F#3', 'A3', 'D4'], 4.22, 1.0, 0.38, 0.05, 0.45, 2300); low(['D3', 'A3'], 3.4, 1.7, 0.16, 'a', 0.6, 0.5); put(boom(1.8, 0.34, 55, 30), 4.26); put(swell_cym(1.4, 0.10), 2.86)
# 3. the village: the walking tune
V0 = 5.27; drum(V0, 8.0, 'D.TtD.T.', 0.30); sz([('D4', 0, .5), ('F#4', .5, .5), ('G4', 1, .5), ('A4', 1.5, 1), ('Bb4', 2.5, .25), ('A4', 2.75, .25), ('G4', 3, .5), ('F#4', 3.5, .5), ('D4', 4, .6)], V0, 0.24); [put(saz(hz(q), 1.2, 0.17), V0 + b * BT, 1.0, -0.25) for q, b in [('D3', 0), ('A3', 1), ('D3', 2), ('G3', 3), ('D3', 4)]]; ny([('A5', 1.5, 1.6), ('F#5', 3.4, 1.0)], V0, 0.09)
# 4. the pick: the tune loses its footing
st(['D3', 'Eb3'], 8.04, 2.05, 0.15, 0.5, 0.3, 1100); ost(8.04, 10.05, ['D3', 'A3', 'D3', 'Bb3', 'D3', 'A3', 'C4', 'Bb3'], 0.16); [put(frame(0.26, 3), h) for h in (8.42, 8.92, 9.38)]
# 5. the passage: hollow
put(pad(['D2', 'A2'], 2.5, 0.24, 0.5, 0.6), 10.1); ny([('D5', 0, 1.1), ('Eb5', 1.15, .5), ('D5', 1.7, 1.4)], 10.42, 0.15, 0.1); put(frame(0.24, 5), 11.12); st(['A2', 'Bb2'], 11.2, 1.1, 0.10, 0.4, 0.4, 800)
# 6. no ordinary basement
ost(12.37, 14.7, ['D3', 'D4', 'A3', 'D4', 'C4', 'A3', 'Bb3', 'A3'], 0.17); drum(12.37, 14.7, 'D..tD.t.', 0.26); st(['D2', 'A2', 'F#3'], 12.37, 2.3, 0.20, 0.4, 0.3, 1100); put(riser(0.7, 0.07, 400, 4000), 14.05)
# 7-8. the name, then down: the ground note steps lower each time a level goes by
put(boom(1.6, 0.30, 55, 30), 15.46); st(['D2', 'A2', 'D3', 'F#3', 'A3'], 14.76, 1.7, 0.26, 0.15, 0.3, 1700); sz([('D4', 0, .4), ('A4', .45, .4), ('D5', .9, 1.2)], 14.85, 0.22)
for j, (r, ch) in enumerate([('D3', 'F#3 A3'), ('C3', 'E3 G3'), ('Bb2', 'D3 F3'), ('A2', 'C#3 E3'), ('G2', 'Bb2 D3'), ('A2', 'C#3 E3 G3')]):
    a = 16.36 + 0.73 * j; st([r] + ch.split(), a, 0.75, 0.22 + 0.022 * j, 0.06, 0.2, 1200 + 180 * j); put(frame(0.26 + 0.02 * j, j), a); put(rim(0.09, j), a + 0.365, 1.0, 0.2); [put(saz(hz(q) * 2, 0.7, 0.17), a + 0.122 * i, 1.0, -0.2) for i, q in enumerate([r] + ch.split()[:2] + [r] + ch.split()[:2])]
put(swell_cym(1.2, 0.08), 19.5)
# 9-13a. tunnels, kitchens, stores, wells: the drum leads, one lute phrase to a room
drum(20.76, 24.6, 'D.TtDDT.', 0.36); ost(20.76, 24.6, ['D3', 'D4', 'F#4', 'D4', 'G4', 'F#4', 'Eb4', 'D4'], 0.19); st(['D2', 'A2'], 20.76, 3.8, 0.22, 0.2, 0.3, 900)
for q, a in [('A4', 21.42), ('Bb4', 22.3), ('C5', 23.06), ('D5', 24.0)]: put(saz(hz(q), 1.0, 0.24), a, 1.0, 0.15); put(saz(hz(q) / 2, 1.0, 0.16), a, 1.0, 0.1)
# 13b. the church: a held note and a sung line, no drum
put(voices(['D3', 'A2'], 2.1, 0.24, 0.25, 0.5, 'o', 5, 41), 24.62); put(voices(['F#3'], 0.8, 0.13, 0.2, 0.2, 'a', 4, 42), 24.75, 1.0, 0.1); put(voices(['G3'], 0.45, 0.13, 0.08, 0.15, 'a', 4, 43), 25.55, 1.0, 0.1); put(voices(['A3'], 0.8, 0.15, 0.08, 0.4, 'a', 4, 44), 26.0, 1.0, 0.1); st(['D3', 'A3', 'D4'], 24.7, 2.0, 0.10, 0.6, 0.4, 1300); put(bigben(hz('D4'), 2.4, 0.07), 24.64)
# 14. thousands
st(['G2', 'D3', 'G3', 'Bb3'], 26.7, 1.05, 0.24, 0.1, 0.2, 1700); st(['D2', 'A2', 'D3', 'F#3', 'A3'], 27.75, 1.05, 0.28, 0.08, 0.3, 1900); drum(26.72, 28.7, 'D.tTD.t.', 0.30); sz([('G4', 0, .5), ('A4', .5, .5), ('Bb4', 1, .6), ('A4', 1.7, .8), ('F#4', 2.5, .5)], 26.72, 0.21)
# 15. the stone rolls: low strings climb by half steps under a drum that gets closer together
for j, r in enumerate(['D2', 'Eb2', 'E2', 'F2', 'F#2']): st([r, r[:-1] + '3'], 28.78 + 0.545 * j, 0.6, 0.22 + 0.03 * j, 0.04, 0.12, 900 + 160 * j)
a = 28.76; g = 0.36
while a < 31.35: put(frame(0.22 + 0.10 * (a - 28.76) / 2.6, int(a * 9)), a); a += g; g = max(0.14, g * 0.93)
put(timp(hz('D2'), 0.7), 31.5); st(['D2', 'A2'], 31.5, 0.75, 0.26, 0.01, 0.5, 900)
# 16. shut out: just the hits
[put(timp(hz(q), 0.42 + 0.05 * j), h) for j, (h, q) in enumerate([(32.42, 'D2'), (32.78, 'D2'), (33.14, 'Eb2'), (33.5, 'D2')])]; put(tremolo(['D3', 'Eb3', 'A3'], 1.55, 0.12, 11, 1500, 0.2, 0.3), 32.24)
# 17. the people below: the village tune again, slow and wide
W = 0.80; st(['D2', 'A2', 'D3', 'F#3'], 33.9, 1.6, 0.26, 0.35, 0.35, 1500); st(['G2', 'D3', 'G3', 'Bb3'], 35.4, 1.3, 0.27, 0.2, 0.3, 1600); st(['D2', 'A2', 'F#3', 'A3', 'D4'], 36.6, 1.4, 0.30, 0.2, 0.4, 1900); low(['D3', 'A3'], 33.95, 3.7, 0.12, 'a', 0.8, 0.6)
ny([('D5', 0, .5), ('F#5', .5, .5), ('G5', 1, .5), ('A5', 1.5, 1.2), ('Bb5', 2.7, .3), ('A5', 3.0, .5), ('F#5', 3.55, 1.0)], 34.0, 0.17, 0.1, W); [put(frame(0.24, j), 33.92 + W * j) for j in range(5)]
# 18. and above: the lute alone with a light drum, then it follows the camera down
drum(37.95, 41.3, 'D.tTD.t.', 0.24); sz([('D4', 0, .5), ('F#4', .5, .5), ('A4', 1, .8), ('G4', 2, .5), ('F#4', 2.5, .5), ('Eb4', 3, .5), ('D4', 3.5, 1), ('A3', 4.6, .6)], 37.97, 0.22); put(pad(['D3', 'A3'], 3.6, 0.13, 0.6, 0.6), 37.95); st(['G2', 'D3', 'Bb3'], 39.7, 1.7, 0.15, 0.5, 0.4, 1200)
# 19. home: nearly nothing
put(pad(['Bb2', 'F3', 'D4'], 1.9, 0.18, 0.5, 0.5), 41.45); sz([('D5', 0, .5), ('C5', .55, .5), ('Bb4', 1.1, .5), ('A4', 1.65, 1)], 41.62, 0.17)
# 20. the lamps, lit once more, and home
for j, q in enumerate(['A5', 'G5', 'F#5', 'D5', 'C5', 'A4', 'G4', 'F#4', 'D4']): put(saz(hz(q), 1.6, 0.17), 43.32 + 0.18 * j, 1.0, -0.4 + 0.1 * j)
st(['G2', 'D3', 'G3', 'Bb3'], 43.2, 0.95, 0.24, 0.3, 0.2, 1500); st(['A2', 'E3', 'G3', 'C#4'], 44.05, 0.75, 0.26, 0.08, 0.15, 1700); st(['D2', 'A2', 'D3', 'F#3', 'A3', 'D4'], 44.76, 2.8, 0.36, 0.06, 1.8, 2000); low(['D3', 'A3', 'F#4'], 44.76, 1.9, 0.14, 'a', 0.25, 0.9); put(boom(2.2, 0.32, 55, 30), 44.76); put(frame(0.34, 9), 44.76)
sz([('D4', 0, .5), ('F#4', .4, .5), ('A4', .8, .8), ('D5', 1.6, 2.2)], 44.95, 0.22); ny([('A5', 1.7, 2.0)], 44.95, 0.09)
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.0), (47.6, 1.0)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
IN = [(-0.3, 2.8, 1), (8.0, 14.8, 1), (20.6, 33.9, 1), (41.3, 43.3, .7)]; bed(air(45, 260), IN, 0.0075, 0.1); bed(air(150, 420), IN, 0.0030, -0.2)   # still air in a rock room
DEEP = [(2.6, 5.3, 1), (16.3, 20.8, 1), (33.8, 38.0, 1), (43.1, 48.0, .8)]; bed(air(50, 300), DEEP, 0.0070, -0.1); bed(air(260, 700), DEEP, 0.0020, 0.3)
OUT = [(5.15, 8.1, 1), (37.85, 41.5, 1)]; bed(air(70, 650), OUT, 0.0060, -0.35); bed(air(90, 1400), OUT, 0.0050, 0.35)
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
music_g = 10 ** ((v_db - 13 - m_db) / 20)
fx.y *= 2.5; amb *= 4.2
mix = np.stack([voice, voice]) * 0.95 + music * music_g * (1 - 0.38 * duckv) + fx.y * (1 - 0.42 * duckv) + amb * (1 - 0.25 * duckv)
fo = int(1.0 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')


# ================= THEY DREW MICKEY WITHOUT ASKING: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music (and nothing borrowed from any cartoon).
# The score is original. It starts as a loose early-1970s San Francisco groove (wah guitar, electric piano, organ, bass, brushed kit), freezes in
# the boardroom, tightens into strings and timpani for the courtrooms, thinks aloud on vibes while the drawings are compared, comes back to
# the groove at the blackboard, and ends as a little upright-piano rag from a 1920s picture house.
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

def chalk(d, vel=1.0, seed=3):   # chalk on slate: strokes with a tap at the start of each
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n); at = 0.0
    while at < d - 0.05:
        L = r.uniform(0.05, 0.12); m = min(int(L * SR), n - int(at * SR)); i = int(at * SR); u = tt(m); x[i:i + m] += r.uniform(0.5, 1) * (filt(r.standard_normal(m), 1800, 6500) * np.sin(np.pi * np.clip(u / L, 0, 1)) * 0.5 + filt(r.standard_normal(m), 700, 3000) * np.exp(-u * 260)); at += L + r.uniform(0.015, 0.05)
    return vel * norm(x)
def ding(vel=1.0, f=1180):   # a cable car's brass gong
    n = int(1.1 * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * q) for m, a, q in [(1, 1, 5), (2.01, .5, 7), (2.76, .5, 9), (5.2, .2, 14)])) * np.minimum(1, t / 0.0008)
def typekey(vel=1.0, seed=1):
    r = np.random.default_rng(seed); n = int(0.07 * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 1200, 7000) * np.exp(-t * 130) + 0.5 * np.sin(2 * np.pi * 240 * t) * np.exp(-t * 80))
def projector(d, vel=1.0, seed=4):   # sprockets and shutter: 24 little clacks a second over a motor
    r = np.random.default_rng(seed); n = int(d * SR); x = 0.10 * filt(r.standard_normal(n), 80, 700); m = int(0.03 * SR); u = tt(m)
    for j in range(int(d * 24)): i = int(j / 24 * SR); k = min(m, n - i); x[i:i + k] += (0.9 if j % 2 else 0.6) * (filt(r.standard_normal(m), 900, 5200) * np.exp(-u * 210))[:k]
    return vel * norm(x)
def pressbeat(vel=1.0, seed=2):   # one turn of the press: clunk, hiss, clack
    n = int(0.46 * SR); x = np.zeros(n); a = thud(1.0, seed, 88); x[:len(a)] += a[:n]; i = int(0.2 * SR); b = filt(nz(n - i), 1500, 7000) * np.exp(-tt(n - i) * 26); x[i:] += 0.25 * b; c = click(1.0, 0.02, 700, 5000); j = int(0.3 * SR); x[j:j + len(c)] += 0.45 * c; return vel * norm(x)
# ---- 1. hook: your pen, inking ----
fx.add(pen(2.0, 1.0, 5), 0.06, 0.030, 0.15); fx.add(swish(1.0, 0.22, 3), 0.0, 0.020); fx.add(tap(0.8), 2.12, 0.020, 0.2); fx.add(paper(0.7, 0.3), 1.3, 0.006, -0.5)
# ---- 2, 3. the warehouse ----
fx.add(fade(murmur(4.2, 1.0, 13, 6), 0.3, 0.3), 2.3, 0.008, 0.3); fx.add(pen(1.6, 0.8, 9), 2.6, 0.008, -0.5); flutter(2.5, 6, 0.3, 0.007, 5); fx.add(creak(0.3, 1.0, 240, 31), 3.3, 0.009, 0.4); fx.add(silk(0.3, 1.0, 25), 3.0, 0.010, 0.2); fx.add(paper(0.9, 0.3), 5.0, 0.013, 0.3); fx.add(silk(0.3, 1.0, 26), 5.7, 0.008)
# ---- 4. the press: a cover drops onto the belt every 0.487 s ----
fx.add(wheels(2.3, 1.0, 6), 6.45, 0.016)
for j in range(5): fx.add(pressbeat(1.0, 30 + j), 6.55 + 0.487 * j, 0.034, -0.1); fx.add(paper(0.8, 0.2), 6.75 + 0.487 * j, 0.010, 0.2)
fx.add(swish(1.0, 0.5, 36), 7.82, 0.030); fx.add(paper(1.0, 0.35), 8.36, 0.022)
# ---- 5, 6. the rack and the street ----
fx.add(paper(0.8, 0.3), 9.25, 0.010, -0.3); fx.add(paper(0.8, 0.3), 9.5, 0.010, 0.3); fx.add(fade(murmur(3.4, 1.0, 23, 9), 0.2, 0.3), 8.75, 0.011)
for at in (10.32, 10.56, 11.5): fx.add(ding(1.0), at, 0.013, -0.4)
fx.add(wheels(2.1, 1.0, 71), 10.1, 0.016, -0.35); flutter(10.4, 5, 0.3, 0.008, 8); steps(10.2, 6, 0.33, 0.008, 0.3, boot, 24)
# ---- 7. the boardroom: it slides down the table; both hands come down ----
fx.add(swish(1.0, 0.6, 27) , 12.25, 0.026, 0.0); fx.add(paper(0.9, 0.5), 12.3, 0.014); fx.add(tap(1.0), 12.84, 0.030); fx.add(silk(0.3, 1.0, 40), 12.95, 0.008); fx.add(thud(1.0, 28, 82), 13.32, 0.072); fx.add(tap(1.0), 13.325, 0.030)
for j, p in enumerate([-.5, .5, -.3]): fx.add(clink(0.7, 20 + j), 13.35 + 0.05 * j, 0.007, p)
fx.add(creak(0.3, 1.0, 230, 33), 13.65, 0.010, 0.4)
# ---- 8. filed ----
fx.add(paper(1.0, 0.35), 14.18, 0.016, 0.3); fx.add(stampx(1.0), 14.98, 0.074); fx.add(paper(0.7, 0.2), 15.2, 0.008)
for j in range(12): fx.add(typekey(1.0, 50 + j), 14.25 + 0.118 * j + 0.03 * hsh(j, 4) + (0.25 if j > 5 else 0), 0.008, -0.6)
# ---- 9. the artists walk in ----
fx.add(creak(0.6, 1.0, 180, 41), 15.55, 0.018); fx.add(thud(1.0, 42, 70), 16.05, 0.026)
for q, (o, p) in enumerate([(0, -.3), (0.09, .3), (0.21, -.1), (0.3, .15)]):
    for j, at in enumerate(walk_steps(15.7 + o, 0.95, 0.42, 15.95, 17.7)): fx.add(boot(1.0, 60 + j + 7 * q), at, 0.019, p)
fx.add(fade(murmur(2.0, 1.0, 45, 8), 0.2, 0.4), 15.9, 0.012)
# ---- 10. exhibits A and B ----
fx.add(silk(0.3, 1.0, 47), 17.76, 0.012, -0.3); fx.add(tap(0.9), 17.98, 0.018, -0.4); fx.add(swish(0.8, 0.45, 48), 18.5, 0.014); fx.add(silk(0.3, 1.0, 49), 18.75, 0.012, 0.3); fx.add(tap(0.9), 19.02, 0.018, 0.4)
# ---- 11. the joke, held up in court ----
fx.add(paper(1.0, 0.35), 20.2, 0.018, -0.2); fx.add(fade(filt(crowd(1.3, 1.0, 59, 1.05), 200, 2400), 0.15, 0.6), 20.7, 0.011)
for j in range(5): fx.add(paper(0.6, 0.14), 20.55 + 0.25 * j, 0.005, -0.2)
# ---- 12. the wall that says it ----
fx.add(fade(murmur(2.8, 1.0, 73, 8), 0.3, 0.4), 22.1, 0.010); fx.add(ding(1.0), 22.55, 0.004, 0.6); fx.add(ding(1.0), 22.8, 0.004, 0.6); fx.add(wheels(1.4, 1.0, 74), 23.2, 0.007, 0.5)
# ---- 13. the courthouse, 1978 ----
fx.add(fade(murmur(2.1, 1.0, 81, 9), 0.2, 0.3), 24.75, 0.012); fx.add(wheels(1.7, 1.0, 82), 24.9, 0.018, -0.3); steps(24.9, 7, 0.26, 0.013, 0.1, boot, 83); fx.add(flap(0.6, 1.0, 12), 25.0, 0.008, -0.6); fx.add(flap(0.6, 1.0, 12), 25.9, 0.007, -0.6)
# ---- 14. three judges ----
fx.add(silk(0.5, 1.0, 85), 26.85, 0.014); fx.add(creak(0.35, 1.0, 210, 86), 27.15, 0.012); fx.add(silk(0.3, 1.0, 87), 27.9, 0.008); fx.add(fade(murmur(0.8, 1.0, 88, 6), 0.1, 0.4), 28.0, 0.009)
# ---- 15. the ruling lands on the desk ----
fx.add(swish(0.9, 0.24, 89), 28.74, 0.018); fx.add(thud(1.0, 90, 95), 28.96, 0.040); fx.add(paper(1.0, 0.35), 28.96, 0.018); fx.add(pen(0.5, 1.0, 91), 29.1, 0.012, 0.2)
# ---- 16. the sheet of film slides over the drawing: click, they match ----
fx.add(swish(0.8, 1.0, 92), 30.25, 0.018, 0.2); fx.add(paper(0.7, 0.8), 30.3, 0.012, 0.2); fx.add(tap(1.0), 31.34, 0.034); fx.add(click(1.0, 0.02, 900, 6000), 31.34, 0.016)
for j, at in enumerate([32.5, 32.7, 32.92, 33.14, 33.36]): fx.add(tap(0.9), at + 0.08, 0.026, [-.4, .4, .1, -.2, .0][j]); fx.add(swish(0.7, 0.14, 93 + j), at - 0.06, 0.010)
# ---- 17. the front page ----
fx.add(swish(1.0, 0.45, 98), 33.9, 0.030); fx.add(thud(1.0, 99, 90), 34.34, 0.052); fx.add(paper(1.0, 0.4), 34.34, 0.020)
for at, p in [(34.7, .5), (35.05, -.5), (35.6, .3)]: fx.add(shutter(1.0), at, 0.009, p)
# ---- 18. the blackboard ----
fx.add(chalk(0.84, 1.0, 3), 36.38, 0.016, 0.1); fx.add(chalk(0.44, 1.0, 4), 37.18, 0.015, 0.1); fx.add(chalk(0.3, 1.0, 5), 37.88, 0.018); fx.add(silk(0.3, 1.0, 101), 38.15, 0.007)
# ---- 19. the pen goes down ----
fx.add(silk(0.4, 1.0, 102), 38.8, 0.010, 0.3); fx.add(tap(0.8), 39.32, 0.020, 0.3); fx.add(click(0.7, 0.02, 1500, 6000), 39.38, 0.008, 0.4)
# ---- 20. the picture show ----
fx.add(click(1.0, 0.03, 500, 4500), 40.32, 0.028); pj = projector(3.9, 1.0); fx.add(pj * seg(len(pj), 0.5, 0.5), 40.34, 0.015); fx.add(fade(filt(crowd(1.1, 1.0, 104, 1.05), 200, 2400), 0.2, 0.6), 41.5, 0.006)
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.3), (44.2, 1.3)]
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

# ---- the band ----
def wah(f, dur=0.22, vel=0.2, up=True):   # a clipped guitar chord tone through a rocking wah pedal
    x = pluck(f, dur, 0.6, 0.990); n = len(x); u = np.linspace(0, 1, n); a = filt(x, 420, 900, 2); b = filt(x, 1100, 2300, 2); g = u if up else 1 - u; return vel * norm(a * (1 - g) + 1.3 * b * g + 0.15 * x) * seg(n, 0.001, 0.05)
def wahch(ch, at, dur, vel, pan=0.4, up=True):
    for j, nm in enumerate(ch): put(wah(hz(nm), dur, vel, up), at + 0.006 * j, 1.0, pan)
def ep(f, dur=1.2, vel=0.2):   # electric piano: a tine and its bark
    n = int(dur * SR); t = tt(n); m = 1.6 * np.exp(-t * 6) * np.sin(2 * np.pi * f * t) + 0.35 * np.exp(-t * 22) * np.sin(2 * np.pi * 14 * f * t); return vel * norm(np.sin(2 * np.pi * f * t + m) * np.exp(-t * 2.4)) * (0.88 + 0.12 * np.sin(2 * np.pi * 5.2 * t)) * seg(n, 0.002, 0.12)
def epch(ch, at, dur, vel):
    for j, nm in enumerate(ch): put(ep(hz(nm), dur, vel), at + 0.008 * j, 1.0, -0.35 + 0.1 * j)
def tonew(ch, dur, vel=0.12, rel=0.2):   # tonewheel organ with a slow rotating speaker
    n = int((dur + rel) * SR); t = tt(n); x = np.zeros(n)
    for nm in ch:
        f = hz(nm)
        for m, a in [(0.5, .6), (1, 1), (1.5, .55), (2, .6), (3, .2), (4, .18)]: x += a * np.sin(2 * np.pi * f * m * t + 0.05 * m * np.sin(2 * np.pi * 5.9 * t))
    return vel * norm(x) * (0.85 + 0.15 * np.sin(2 * np.pi * 5.9 * t)) * np.minimum(1, t / 0.012) * np.clip((dur + rel - t) / rel, 0, 1)
def ebass(f, dur=0.3, vel=0.4):
    n = int((dur + 0.04) * SR); t = tt(n); x = np.sin(2 * np.pi * f * t) + 0.55 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6) + 0.3 * np.sin(6 * np.pi * f * t) * np.exp(-t * 10) + 0.12 * filt(nz(n), 700, 2500) * np.exp(-t * 90); return vel * norm(x) * np.exp(-t * 2.2) * np.minimum(1, t / 0.003) * np.clip((dur + 0.04 - t) / 0.04, 0, 1)
def snare(vel=0.2): n = int(0.2 * SR); t = tt(n); return vel * norm(filt(nz(n), 1100, 8000) * np.exp(-t * 26) + 0.6 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 28))
def vibes(f, dur=1.8, vel=0.2): n = int(dur * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + 0.25 * np.sin(8 * np.pi * f * t) * np.exp(-t * 12)) * (0.8 + 0.2 * np.sin(2 * np.pi * 5 * t)) * np.minimum(1, t / 0.002) * seg(n, 0.001, 0.2)
CH = {'Am': (['A1', 'E2', 'G2', 'A2'], ['G3', 'C4', 'E4']), 'D9': (['D2', 'A2', 'C3', 'D2'], ['F#3', 'C4', 'E4']), 'C': (['C2', 'G2', 'A2', 'C3'], ['G3', 'C4', 'E4']), 'F': (['F1', 'C2', 'D2', 'F2'], ['A3', 'C4', 'E4']), 'G': (['G1', 'D2', 'E2', 'G2'], ['G3', 'B3', 'D4']), 'E7': (['E2', 'B1', 'D2', 'E2'], ['G#3', 'D4', 'G4'])}
def groove(t0, prog, b, drum=1.0, gtr=1.0, keys=1.0, bass=1.0, sw=0.14):   # prog: chord name for each beat; swung sixteenths
    for i, c in enumerate(prog):
        q = b / 4; T0 = t0 + i * b; s16 = lambda k: T0 + q * k + (sw * q if k % 2 else 0); lo, hi = CH[c]; e = i % 2
        for k, nm, d, v in ([(0, lo[0], 0.30, 1), (3, lo[2], 0.10, .7)] if not e else [(0, lo[3], 0.12, .8), (2, lo[1], 0.16, .9), (3, lo[2], 0.10, .7)]): put(ebass(hz(nm), d, 0.42 * v * bass), s16(k))
        if drum:
            if not e: put(kick(0.36 * drum), s16(0)); put(kick(0.22 * drum), s16(3))
            else: put(snare(0.17 * drum), s16(0), 1.0, 0.08)
            for k in range(4): put(hat(0.05 * drum * (1.5 if k == 2 else 0.8)), s16(k), 1.0, 0.3)
        if gtr:
            for k, up in ([(1, True), (2, False)] if not e else [(0, False), (1, True), (3, False)]): wahch(hi, s16(k), 0.13, 0.075 * gtr, 0.45, up)
        if keys and not e: epch(hi, s16(0), b * 1.7, 0.085 * keys)
B1 = 12.2 / 22
# ---- the studio: the groove starts thin, under the pen, then the whole band comes in ----
groove(0.0, ['Am'] * 4, B1, drum=0.35, gtr=1.0, keys=0.8); put(boom(1.4, 0.26), 0.02); put(rev_cymbal(0.9, 0.08), 2.22 - 0.9)
groove(4 * B1, ['Am', 'Am', 'D9', 'D9', 'Am', 'Am', 'D9', 'D9'], B1, 0.9); put(cymbal(0.07), 4 * B1); put(tonew(['E4', 'G4', 'C5'], 1.9, 0.05), 4 * B1, 1.0, -0.4); put(tonew(['E4', 'F#4', 'C5'], 1.0, 0.05), 6 * B1, 1.0, -0.4)
MEL = [('A4', 0, .5), ('C5', .75, .4), ('D5', 1.5, .3), ('E5', 2, .9), ('D5', 3.25, .3), ('C5', 3.75, .5)]   # the tune, on organ
for nm, bt, d in MEL: put(tonew([nm], d * B1, 0.10, 0.06), (8 + bt) * B1, 1.0, -0.2)
# ---- the press runs: heavier, climbing ----
groove(12 * B1, ['F', 'F', 'G', 'G'], B1, 1.1, 1.1); groove(16 * B1, ['C', 'E7'], B1, 1.0, 1.2); groove(18 * B1, ['Am', 'Am', 'D9', 'D9'], B1, 1.1, 1.2); put(cymbal(0.09), 12 * B1); put(cymbal(0.07), 18 * B1)
for nm, bt, d in [('A4', 12, .7), ('C5', 13, .7), ('B4', 14, .7), ('D5', 15, .7), ('E5', 16, .8), ('G#4', 17, .7), ('A4', 18, .4), ('C5', 18.75, .4), ('E5', 19.5, .3), ('F#5', 20, .9), ('E5', 21.25, .5)]: put(tonew([nm], d * B1, 0.11, 0.06), bt * B1, 1.0, -0.2)
# ---- the boardroom: the band stops dead; a held breath, a bassoon, the slam ----
st(['A2', 'E3', 'Bb3'], 12.2, 1.1, 0.15, 0.3, 0.05, 1100); put(tremolo(['E4', 'F4'], 1.05, 0.07, 12, 1700, 0.6, 0.05), 12.25)
line([('A2', 12.3, .16), ('Bb2', 12.5, .16), ('B2', 12.7, .16), ('C3', 12.9, .3)], lambda nm, at, d: put(bassoon(hz(nm), d, 0.17), at, 1.0, 0.2))
put(brass(['A1', 'E2', 'Bb2', 'E3'], 0.8, 0.30, 0.01, 0.4, 2200), 13.32); put(boom(1.6, 0.46), 13.32); put(timp(hz('A1'), 0.3), 13.32)
# ---- filed: a tight ostinato, the stamp on the beat ----
OS = 0.875 / 4
def ost(t0, n, notes, q, vel=0.22, pan=-0.2):
    for j in range(n): put(pizz(hz(notes[j % len(notes)]), vel * (1.15 if j % 4 == 0 else 0.8)), t0 + q * j, 1.0, pan)
ost(14.23, 8, ['A2', 'C3', 'E3', 'C3', 'F2', 'C3', 'E3', 'C3'], OS); st(['A2', 'E3', 'C4'], 14.2, 0.75, 0.13, 0.1, 0.05); put(boom(1.2, 0.36), 14.98); st(['F2', 'C3', 'A3'], 14.98, 0.95, 0.19, 0.02, 0.1, 1700)
# ---- up the aisle: a sly march ----
for j in range(4): put(timp(hz('D2') if j % 2 == 0 else hz('A1'), 0.24), 15.95 + 0.45 * j); put(snare(0.05), 15.95 + 0.45 * j + 0.225, 1.0, 0.2)
st(['D3', 'A3', 'F4'], 15.95, 0.88, 0.17, 0.05, 0.08, 1600); st(['E3', 'B3', 'G#4'], 16.85, 0.86, 0.18, 0.05, 0.08, 1700); ost(15.95, 8, ['D3', 'F3', 'A3', 'F3', 'E3', 'G#3', 'B3', 'D4'], 0.225, 0.18)
# ---- exhibit A ... exhibit B: the same three notes, then the same three notes out of tune with themselves ----
for j, nm in enumerate(['A4', 'C5', 'E5']): put(vibes(hz(nm), 1.4, 0.20), 17.8 + 0.18 * j, 1.0, -0.4); put(wah(hz(nm), 0.3, 0.22, j % 2 == 0), 18.95 + 0.18 * j, 1.0, 0.4); put(ep(hz(nm), 1.0, 0.10), 18.95 + 0.18 * j, 1.0, 0.3)
st(['A2', 'E3', 'C4'], 17.78, 1.1, 0.14, 0.08, 0.1); st(['F2', 'C3', 'A3', 'Eb4'], 18.95, 0.95, 0.18, 0.04, 0.1, 1900); put(timp(hz('F2'), 0.2), 18.95)
# ---- it's a parody: the groove sneaks back in, then opens up at the wall ----
B2 = 4.9 / 9
groove(19.9, ['Am', 'Am', 'D9', 'D9'], B2, 0.55, 1.2, 0.8); line([('E4', 20.0, .15), ('G4', 20.2, .12), ('A4', 20.45, .25), ('G4', 21.0, .12), ('E4', 21.2, .25)], lambda nm, at, d: put(bassoon(hz(nm) / 2, d, 0.15), at, 1.0, -0.3))
groove(19.9 + 4 * B2, ['F', 'G', 'C', 'C', 'G'], B2, 1.0, 0.8, 1.0); put(cymbal(0.09), 19.9 + 4 * B2)
for ch, bt, d in [(['A3', 'C4', 'F4'], 4, .95), (['B3', 'D4', 'G4'], 5, .95), (['C4', 'E4', 'G4', 'C5'], 6, 1.9), (['B3', 'D4', 'G4'], 8, .9)]: put(tonew(ch, d * B2, 0.13, 0.08), 19.9 + bt * B2, 1.0, -0.2)
# ---- 1978: broad and grave ----
for at, ch, d in [(24.82, ['A1', 'E2', 'C3', 'A3'], .93), (25.77, ['F2', 'C3', 'A3', 'F4'], .92), (26.72, ['D2', 'A2', 'F3', 'D4'], .7), (27.42, ['E2', 'B2', 'E3', 'G#3'], .6)]: st(ch, at, d, 0.24, 0.08, 0.2, 1700); put(timp(hz(ch[0]) * (2 if ch[0] == 'A1' else 1), 0.26), at)
line([('E4', 24.82, .9), ('F4', 25.77, .5), ('G4', 26.3, .4), ('A4', 26.72, .68), ('G#4', 27.42, .6)], lambda nm, at, d: put(horn(hz(nm), d + 0.1, 0.22), at, 1.0, -0.15)); put(cymbal(0.06), 24.82)
put(brass(['A1', 'E2', 'A2', 'C3'], 0.9, 0.30, 0.02, 0.4, 2200), 28.08); put(boom(1.8, 0.44), 28.08); st(['A2', 'E3', 'C4'], 28.08, 0.75, 0.20, 0.03, 0.1, 1800); put(timp(hz('E2'), 0.24), 28.96); st(['E2', 'B2', 'G3', 'D4'], 28.96, 0.9, 0.17, 0.03, 0.15, 1500)
# ---- laid over each other: vibes left, the copy on the right, closing up until they are one ----
VS = ['A4', 'E5', 'D5', 'C5', 'G4', 'E5', 'B4', 'C5']
for j, nm in enumerate(VS): at = 30.0 + 0.24 * j; gap = 0.12 * max(0, 1 - j / 5.5); put(vibes(hz(nm), 1.3, 0.19), at, 1.0, -0.5); put(ep(hz(nm), 1.0, 0.12), at + gap, 1.0, 0.5)
st(['F2', 'C3', 'A3'], 29.95, 1.35, 0.13, 0.2, 0.1, 1200); st(['A2', 'E3', 'C4', 'E4'], 31.34, 0.95, 0.17, 0.05, 0.1, 1700); put(harp(hz('A2'), 1.2, 0.26), 31.34)
for j, nm in enumerate(['A4', 'B4', 'C5', 'D5', 'E5']): at = [32.58, 32.78, 33.0, 33.22, 33.44][j]; put(vibes(hz(nm), 0.9, 0.20), at, 1.0, -0.3 + 0.15 * j); put(pizz(hz(nm) / 4, 0.26), at)
st(['D2', 'A2', 'F3'], 32.32, 0.85, 0.15, 0.08, 0.06, 1400); st(['E2', 'B2', 'G#3', 'D4'], 33.2, 0.72, 0.17, 0.08, 0.05, 1700)
# ---- the headline ----
r0 = 33.95
for j in range(6): put(snare(0.05 + 0.022 * j), r0 + 0.065 * j, 1.0, 0.1)
B3 = 0.548; put(brass(['A1', 'E2', 'A2', 'C#3', 'G3'], 0.7, 0.28, 0.01, 0.3, 2600), 34.34); put(boom(1.5, 0.42), 34.34); put(cymbal(0.12), 34.34)
groove(34.34, ['Am', 'D9', 'D9', 'F'][:1] + ['Am', 'D9', 'D9'], B3, 1.0, 1.1); put(tonew(['C4', 'E4', 'G4'], 1.0, 0.08), 34.34, 1.0, -0.3); put(tonew(['C4', 'E4', 'F#4'], 0.9, 0.08), 34.34 + 2 * B3, 1.0, -0.3)
# ---- how far? the same groove, thinking ----
groove(34.34 + 4 * B3 - 0.23, ['F', 'F', 'G', 'E7'], B3, 0.5, 0.7, 1.2); 
for nm, at, d in [('A4', 36.4, .3), ('C5', 36.75, .3), ('E5', 37.1, .45), ('D5', 37.6, .3), ('B4', 37.95, .4)]: put(vibes(hz(nm), 1.1, 0.17), at, 1.0, 0.2)
# ---- it all started here: electric piano alone, then the old piano ----
for at, ch, d in [(38.52, ['F2', 'C3', 'A3', 'E4'], 0.95), (39.42, ['G2', 'D3', 'B3', 'F4'], 1.0)]:
    for j, nm in enumerate(ch): put(ep(hz(nm), d + 0.6, 0.15), at + 0.05 * j, 1.0, -0.2 + 0.1 * j)
for nm, at in [('C5', 38.75), ('D5', 39.0), ('E5', 39.25), ('G5', 39.65), ('F5', 39.95)]: put(vibes(hz(nm), 1.2, 0.15), at, 1.0, 0.3)
rag = np.zeros((2, N)); RB = 0.40; R0 = 40.36
for j, (lo, ch) in enumerate([('C2', 'E3 G3 C4'), ('G2', 'E3 G3 C4'), ('A2', 'G3 C#4 E4'), ('D2', 'F#3 A3 C4'), ('G2', 'F3 G3 B3'), ('C2', 'E3 G3 C4'), ('G2', 'F3 G3 B3')]): put(piano(hz(lo), 0.45, 0.55), R0 + j * RB, 0.55, -0.15, rag); [put(piano(hz(c), 0.22, 0.45), R0 + (j + 0.5) * RB, 0.24, -0.05, rag) for c in ch.split()]
for nm, bt, d in [('E5', 0, .3), ('F5', .25, .2), ('F#5', .5, .2), ('G5', .75, .5), ('E5', 1.25, .2), ('C5', 1.5, .3), ('C#5', 2, .25), ('E5', 2.25, .25), ('A5', 2.75, .5), ('F#5', 3.25, .25), ('D5', 3.5, .3), ('D5', 4, .25), ('G5', 4.25, .4), ('F5', 4.75, .25), ('D5', 5, .3), ('E5', 5.25, .5), ('C5', 5.75, .3), ('B4', 6.25, .25), ('D5', 6.5, .3)]: put(piano(hz(nm), d + 0.25, 0.7), R0 + bt * RB, 0.60, 0.1, rag); put(piano(hz(nm) * 2, d + 0.15, 0.5), R0 + bt * RB, 0.16, 0.15, rag)
for nm in ['C2', 'G2', 'E3', 'C4', 'E4', 'G4', 'C5']: put(piano(hz(nm), 1.1, 0.6), R0 + 7 * RB, 0.36, 0.0, rag)
rag = np.stack([filt(rag[k], 230, 4200, 2) for k in (0, 1)]); music += rag / (np.abs(rag).max() + 1e-9) * 0.62
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.0), (44.2, 1.0)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
IN = [(-0.3, 8.8, 1), (12.1, 22.2, 1), (26.6, 44.6, 1)]; bed(air(60, 420), IN, 0.0060, 0.2); bed(room(DUR, 34)[:N], IN, 0.0050, -0.2)
OUT = [(8.65, 12.3, 1), (22.0, 26.8, 1)]; bed(air(70, 650), OUT, 0.0075, -0.35); bed(air(90, 1000), OUT, 0.0060, 0.35)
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


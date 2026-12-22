# ================= THE MAN WHO SURVIVED BOTH ATOMIC BOMBINGS: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original. Low strings and timpani in D minor carry the first half; both flashes cut it to near silence, and the
# sound of the blast arrives after the light, as it did. From 23.3 s one piano line is left, strings join it as he recovers,
# and it settles in F major: warm and quiet, never bright.
HIP = 0.74
STR = lambda k: 2 * HIP * np.sin(0.48 * k)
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
def glass(dur=1.6, vel=1.0, n_sh=70, seed=5):   # a big pane going: a bright burst, then shards ringing as they land
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    x = 1.0 * filt(r.standard_normal(n), 2200, 13000) * np.exp(-t * 16) + 0.6 * filt(r.standard_normal(n), 900, 5000) * np.exp(-t * 34)
    for _ in range(n_sh):
        at = min(dur - 0.13, r.gamma(2.2, 0.17)); m = int(0.12 * SR); i = int(at * SR); f = r.uniform(2400, 8200); tm = tt(m)
        x[i:i + m] += r.uniform(0.08, 0.4) * np.exp(-at * 0.8) * (np.sin(2 * np.pi * f * tm) + 0.5 * np.sin(2 * np.pi * f * 1.57 * tm)) * np.exp(-tm * r.uniform(35, 80))
    return vel * norm(x) * np.minimum(1, t / 0.0006)
def crunch_wood(vel=1.0, seed=6):   # coachwork against a shopfront: a deep thud, splintering, a metallic clang
    r = np.random.default_rng(seed); n = int(1.0 * SR); t = tt(n)
    x = 1.0 * np.sin(2 * np.pi * np.cumsum(62 * (1 + 1.3 * np.exp(-t * 24))) / SR) * np.exp(-t * 7) + 0.8 * filt(r.standard_normal(n), 150, 2200) * np.exp(-t * 15)
    for _ in range(16):
        m = int(r.uniform(0.008, 0.03) * SR); i = int(r.gamma(1.6, 0.05) * SR); x[i:i + m] += r.uniform(0.2, 0.7) * filt(r.standard_normal(m), 500, 5000) * np.exp(-tt(m) * 160)
    x += 0.22 * sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in [(412, 9), (683, 12), (1130, 16), (1810, 22)])
    return vel * norm(x) * np.minimum(1, t / 0.0008)
def thud(vel=1.0, seed=7, f0=130):   # goods falling onto boards
    r = np.random.default_rng(seed); n = int(0.25 * SR); t = tt(n)
    return vel * norm(np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.6 * np.exp(-t * 40))) / SR) * np.exp(-t * 30) + 0.5 * filt(r.standard_normal(n), 200, 2600) * np.exp(-t * 45))
def boot(vel=1.0, seed=8):   # a nailed boot on York stone
    r = np.random.default_rng(seed); n = int(0.14 * SR); t = tt(n)
    x = np.sin(2 * np.pi * 95 * t) * np.exp(-t * 48) + 0.7 * filt(r.standard_normal(n), 250, 3200) * np.exp(-t * 75); i = int(0.035 * SR); x[i:] += 0.35 * filt(r.standard_normal(n - i), 1800, 7000) * np.exp(-t[:n - i] * 120)
    return vel * norm(x)
def scritch(vel=1.0, seed=9):   # broken glass under a boot
    r = np.random.default_rng(seed); n = int(0.16 * SR); x = np.zeros(n)
    for _ in range(9): m = int(0.02 * SR); i = r.integers(0, n - m); x[i:i + m] += r.uniform(0.3, 1) * np.sin(2 * np.pi * r.uniform(3000, 8000) * tt(m)) * np.exp(-tt(m) * 220)
    return vel * norm(x + 0.3 * filt(r.standard_normal(n), 3000, 10000) * np.exp(-tt(n) * 30))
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
def sparrow(vel=1.0, seed=1):
    r = np.random.default_rng(seed); n = int(0.5 * SR); x = np.zeros(n); at = 0.0
    for _ in range(r.integers(2, 5)):
        m = int(r.uniform(0.04, 0.07) * SR); tm = tt(m); f = r.uniform(3400, 4600) * (1 - 0.18 * np.sin(np.pi * tm / tm[-1])); i = int(at * SR)
        if i + m < n: x[i:i + m] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tm / tm[-1])
        at += r.uniform(0.09, 0.15)
    return vel * norm(x)
def cicadas(dur, seed=1, f=5200):   # the August insects: a rasping band that swells and falls away
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = 0
    for k in range(3):
        fk = f * r.uniform(0.88, 1.12); c = filt(r.standard_normal(n), fk * 0.88, fk * 1.14) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * r.uniform(62, 88) * t))); x = x + c * (0.55 + 0.45 * np.sin(2 * np.pi * r.uniform(0.12, 0.35) * t + r.uniform(0, 6)))
    return norm(x)
def plane(dur, vel=1.0):   # four piston engines a long way up: close low tones beating against each other
    n = int(dur * SR); t = tt(n); x = sum((2 * ((f * t + k * 0.3) % 1) - 1) for k, f in enumerate([71.0, 71.9, 72.7, 70.2])); return vel * norm(filt(x, 60, 420) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.9 * t)))
def flashsnd(vel=1.0):   # the light itself: a dry burst of white, then a thin ringing
    n = int(1.5 * SR); t = tt(n); return vel * norm(filt(nz(n), 1800, 12000) * np.exp(-t * 26) + 0.20 * np.sin(2 * np.pi * 3150 * t) * np.exp(-t * 2.2) * np.minimum(1, t / 0.05) + 0.10 * np.sin(2 * np.pi * 4730 * t) * np.exp(-t * 3.0))
def roar(dur, vel=1.0, seed=3, peak=0.25):   # the blast wave: a wall of low noise that opens fast and rolls away
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); w = r.standard_normal(n); a = np.minimum(1, t / peak) ** 1.5 * np.exp(-np.maximum(0, t - peak) * 2.6 / dur)
    x = filt(w, 24, 160) * 2.4 + filt(w, 120, 700) * np.exp(-np.maximum(0, t - peak) * 1.6) * 0.9 + 0.35 * filt(w, 600, 3500) * np.exp(-np.maximum(0, t - peak) * 4); return vel * norm(x * a * (0.85 + 0.15 * np.sin(2 * np.pi * 6.5 * t + 1)))
def chuff(vel=1.0, seed=1):   # one exhaust beat of a steam engine
    r = np.random.default_rng(seed); n = int(0.17 * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 140, 1900) * np.exp(-t * 24) * np.minimum(1, t / 0.012))
def railjoint(vel=1.0, seed=1):
    r = np.random.default_rng(seed); n = int(0.09 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 190 * t) * np.exp(-t * 60) + 0.7 * filt(r.standard_normal(n), 600, 3600) * np.exp(-t * 90))
def steamwhistle(dur, vel=1.0):
    n = int(dur * SR); t = tt(n); f = 1 - 0.05 * np.exp(-t * 14); x = sum(a * np.sin(2 * np.pi * np.cumsum(h * f * (1 + 0.002 * np.sin(2 * np.pi * 5 * t))) / SR) for h, a in [(466, 1), (554, 0.8), (699, 0.6), (932, 0.2)]) + 0.5 * filt(nz(n), 700, 5000); return vel * norm(x) * np.minimum(1, t / 0.07) * np.clip((dur - t) / 0.25, 0, 1)
def trambell(vel=1.0): return bell(1180, 0.8, vel) + 0.5 * bell(1770, 0.8, vel)
def furin(f=2350, vel=1.0): return bell(f, 1.6, vel) + 0.35 * bell(f * 1.503, 1.6, vel)   # a glass wind bell on the veranda
def hammer(vel=1.0, seed=1):   # a rivet hammer on hull plate
    r = np.random.default_rng(seed); n = int(0.5 * SR); t = tt(n); return vel * norm(sum(np.sin(2 * np.pi * f * t + k) * np.exp(-t * d) for k, (f, d) in enumerate([(610, 12), (977, 16), (1493, 22), (2310, 30)])) + 0.5 * filt(r.standard_normal(n), 300, 5000) * np.exp(-t * 120))
def weld(dur, vel=1.0, seed=2):
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); g = filt((r.random(n) > 0.9985).astype(float), None, 700); return vel * norm(filt(r.standard_normal(n), 1500, 9000) * (0.35 + 9 * np.abs(g)) * (0.7 + 0.3 * np.sign(np.sin(2 * np.pi * 100 * t))))
def shiphorn(dur=2.4, vel=1.0):
    n = int(dur * SR); t = tt(n); x = sum(np.sin(2 * np.pi * 98 * h * t) / h for h in range(1, 7)); return vel * norm(filt(x, 60, 700)) * np.minimum(1, t / 0.25) * np.clip((dur - t) / 0.7, 0, 1)

fx = Bus()
# ---- 1-2. the hook: the flash (1.06) and its sound a moment later; three days on, the same again (2.22) ----
for at, d, v in [(1.06, 0.10, 1.0), (2.22, 0.10, 1.15)]:
    fx.add(flashsnd(1.0), at, 0.05 * v); fx.add(boom(2.6, 1.0, 62, 27), at + d, 0.125 * v); fx.add(roar(2.0, 1.0, int(at * 10)), at + d, 0.085 * v, -0.1)
fx.add(rev_cymbal(0.9, 0.9), 0.17, 0.028); fx.add(rev_cymbal(0.7, 0.9), 1.53, 0.028)
# ---- 3. name: the drawing office: pencils on paper, a wall clock ----
fx.add(pen(2.3, 1.0, 5), 4.35, 0.010, 0.25); fx.add(pen(2.2, 0.8, 6), 4.5, 0.005, -0.5)
for j in range(5): fx.add(click(0.8, 0.02, 1200, 5000), 4.4 + 0.5 * j, 0.006 if j % 2 else 0.008, 0.05)
# ---- 4. city: the tram pulls away, its bell, people and a handcart ----
n = int(2.6 * SR); t_ = tt(n); x = norm(filt(nz(n), 60, 420) + 0.5 * sum(np.sin(2 * np.pi * f * t_) for f in (117, 176, 351))); fx.add(x * env_pts([(0, 1.0), (1.2, 0.6), (2.6, 0.2)], n) * seg(n, 0.2, 0.3), 6.75, 0.026, 0.0)
fx.add(trambell(0.8), 7.0, 0.012, 0.05); fx.add(trambell(0.7), 7.28, 0.011, 0.05)
for j in range(6): fx.add(railjoint(0.8, j), 6.95 + 0.42 * j, 0.012 * (1 - 0.13 * j), 0.0)
fx.add(murmur(2.7, 1.0, 40, 9) * env_pts([(0, 1), (2.7, 0.35)], int(2.7 * SR)), 6.7, 0.011, -0.25)
# ---- 5. road: his steps on the dirt road, slowing to a stop at 10.3, then the engines overhead ----
for at, g in [(9.44, 1.0), (9.81, 1.0), (10.12, 0.6)]: fx.add(footstep(1.0, True), at, 0.034 * g, -0.05)
x = plane(2.3); fx.add(x * env_pts([(0, 0.25), (0.8, 0.6), (1.9, 1.0), (2.3, 1.0)], len(x)) * seg(len(x), 0.3, 0.03), 9.0, 0.036, 0.3)
# ---- 6. bomb: light at 11.28, almost nothing for a second, then the wave crosses the city and reaches the road (12.75) ----
fx.add(flashsnd(1.2), 11.28, 0.075); fx.add(boom(3.0, 0.9, 50, 24), 11.36, 0.085); fx.add(rustle(0.4, 0.8, 90, 1500, 7000), 11.42, 0.010, -0.1); fx.add(thud(0.8, 21, 120), 11.68, 0.030, -0.1)
x = roar(2.2, 1.0, 50, 1.25); fx.add(x, 11.62, 0.12, 0.0); fx.add(boom(2.6, 1.0, 66, 26), 12.84, 0.13)
fx.add(crunch_wood(1.0, 51), 12.86, 0.050, 0.35); fx.add(crunch_wood(0.8, 52), 13.02, 0.035, -0.4); fx.add(glass(1.0, 0.6, 40, 53), 12.92, 0.020, 0.45); fx.add(hiss(1.0, 0.8) * env_pts([(0, 0.2), (0.3, 1), (1.0, 0.2)], int(1.0 * SR)), 12.8, 0.018)
# ---- 7. ruins: three tired men on grit, fires still ticking ----
for w, (off, g, p) in enumerate([(0.0, 1.0, 0.0), (0.17, 0.8, -0.3), (0.31, 0.7, 0.3)]):
    for j, at in enumerate(walk_steps(13.35, 0.62, STR(0.5), 13.4, 15.55, off)): fx.add(footstep(0.9, False), at, 0.024 * g, p); fx.add(rustle(0.12, 0.6, 120, 900, 5000, 60 + j + 9 * w), at + 0.01, 0.007 * g, p)
fx.add(crackle(2.4, 1.0, 26, 13) * seg(int(2.4 * SR), 0.2, 0.3), 13.3, 0.014, 0.35)
# ---- 8. train: exhaust beats, rail joints, a whistle ----
for j in range(15): at = 15.5 + j / 6.0; fx.add(chuff(1.0, j), at, (0.034 if j % 4 == 0 else 0.023) * (0.55 + 0.45 * ease(j / 12)), 0.15)
for j in range(5):
    for d in (0, 0.11): fx.add(railjoint(1.0, 70 + j), 15.58 + 0.5 * j + d, 0.022, -0.1)
n = int(2.5 * SR); fx.add(norm(filt(nz(n), 40, 260)) * seg(n, 0.2, 0.3), 15.48, 0.032); fx.add(steamwhistle(0.8, 0.8), 16.95, 0.013, 0.5)
# ---- 9. three: a gust on the terrace; the counter ticks come from the events ----
fx.add(swish(0.5, 0.5, 30), 18.05, 0.008, -0.2)
# ---- 10. struck: the clock, then the windows ----
for j in range(3): fx.add(click(0.9, 0.02, 1200, 5000), 19.95 + 0.4 * j, 0.008, -0.2)
fx.add(rustle(0.3, 0.6, 60), 20.3, 0.005, -0.1); fx.add(flashsnd(1.2), 20.94, 0.075); fx.add(boom(3.0, 1.0, 66, 26), 21.02, 0.15); fx.add(roar(2.4, 1.0, 60, 0.12), 21.0, 0.13)
fx.add(glass(1.6, 1.0, 110, 61), 21.0, 0.085, -0.15); fx.add(glass(1.4, 0.8, 80, 62), 21.06, 0.050, 0.35); fx.add(crunch_wood(1.0, 63), 21.12, 0.055, 0.2)
for j in range(8): fx.add(thud(0.7, 64 + j, 110 + 50 * hsh(j, 1)), 21.3 + 0.35 * hsh(j, 2), 0.014, -0.5 + hsh(j, 3))
# ---- 11. cloud: the roll of it off the hills ----
fx.add(roar(2.6, 1.0, 70, 0.4), 21.7, 0.060, 0.1); fx.add(boom(2.4, 0.7, 44, 24), 21.9, 0.040)
# ---- 12. rise: dust settling, wood, the last glass, one step ----
for j in range(12): fx.add(bell(2600 + 4000 * hsh(j, 4), 0.25, 1.0) * np.exp(-tt(int(0.25 * SR)) * 18), 23.35 + 1.8 * hsh(j, 5), 0.0042 * (0.4 + 0.6 * hsh(j, 6)), -0.5 + hsh(j, 7))
fx.add(creak(0.5, 0.9, 210, 71), 23.5, 0.010, 0.05); fx.add(creak(0.4, 0.7, 260, 72), 24.1, 0.007, 0.1); fx.add(rustle(0.9, 0.7, 70, 1500, 8000, 73), 23.45, 0.009); fx.add(scritch(0.8, 74), 24.35, 0.007); fx.add(footstep(0.8, False), 24.42, 0.014)
# ---- 13. home: the wind bell, cloth ----
fx.add(furin(2350, 0.8), 25.5, 0.0075, 0.45); fx.add(furin(2110, 0.7), 26.12, 0.0060, 0.45)
for j in range(3): fx.add(rustle(0.22, 0.6, 60, 1200, 6000, 80 + j), 25.6 + 0.36 * j, 0.007, 0.05)
# ---- 14. yard: hammers on plate, an arc welder, steps ----
for j, at in enumerate([26.75, 26.99, 27.23, 27.74, 27.98, 28.22, 28.6]): fx.add(hammer(0.9, 90 + j), at, 0.013 if j % 3 else 0.017, 0.35)
fx.add(weld(2.1, 1.0, 91) * seg(int(2.1 * SR), 0.05, 0.2), 26.7, 0.010, 0.25)
for j, at in enumerate(walk_steps(26.68, 1.1, STR(0.75), 26.7, 28.8)): fx.add(footstep(0.7, True), at, 0.009, -0.35)
# ---- 15. study: the pen, a clock ----
fx.add(pen(1.35, 1.0, 95), 28.85, 0.012, 0.0); fx.add(pen(0.5, 0.8, 96), 30.55, 0.008, 0.0)
for j in range(5): fx.add(click(0.7, 0.02, 900, 4200), 28.9 + 0.5 * j, 0.006, -0.4)
# ---- 16. talk: a big quiet room; two cameras ----
fx.add(shutter(0.8), 31.95, 0.010, -0.4); fx.add(shutter(0.7), 33.0, 0.008, 0.45); fx.add(swish(0.4, 0.3, 97), 31.75, 0.005, -0.1)
# ---- 17. civic: cloth of a bow, the book handed across, keys at the desks (page, pen and seal come from the events) ----
fx.add(swish(0.5, 0.35, 98), 33.8, 0.007, 0.2); fx.add(paper(0.6, 0.25), 34.0, 0.008, 0.05)
for j in range(16): fx.add(click(0.6, 0.015, 1500, 6000), 33.8 + 4.9 * hsh(j, 11), 0.0035, 0.5 if j % 2 else -0.5)
# ---- 18. river: water against the steps ----
for j in range(7): n = int(0.5 * SR); u = tt(n) / 0.5; fx.add(norm(filt(nz(n), 250, 1500) * np.sin(np.pi * u) ** 2), 39.05 + 0.5 * j + 0.12 * hsh(j, 1), 0.008, -0.3 + 0.6 * hsh(j, 2))
# ---- 19. forgot: a ship in the harbour, birds ----
fx.add(shiphorn(2.4), 45.9, 0.010, -0.5)
for j, at in enumerate([42.7, 43.6, 44.5, 45.3, 46.8, 47.7]): fx.add(sparrow(0.9, 100 + j), at, 0.0042, 1.2 * hsh(j, 5) - 0.6)
# ---- overlay events ----
EV = json.load(open('events.json')); nt = 0
for e in EV:
    k, at = e['kind'], e['t']
    if k == 'tick': fx.add(tom(0.9, 78 + 10 * nt, 0.6), at, 0.050 if nt < 3 else 0.060); fx.add(click(1.0, 0.02, 1100, 6000), at, 0.018); nt += 1
    elif k == 'inset': fx.add(paper(0.8, 0.28), at, 0.013, -0.35)
    elif k == 'route':
        n = int(1.25 * SR); fx.add(norm(filt(nz(n), 2200, 7000)) * np.sin(np.pi * tt(n) / 1.25) ** 0.6, at, 0.0055, -0.35); fx.add(click(1.0, 0.03, 700, 4000), at + 1.25, 0.013, -0.45)
    elif k == 'news': fx.add(paper(1.0, 0.42), at, 0.026); fx.add(whoosh(0.4, 0.7), at - 0.08, 0.010)
    elif k == 'pen': fx.add(pen(1.2, 1.0, 120), at, 0.017, 0.0)
    elif k == 'stamp': fx.add(seal_press(1.0), at, 0.075); fx.add(thud(0.9, 121, 95), at, 0.045)
    elif k == 'mark': fx.add(swish(0.7, 0.45, 122), at, 0.013)
    elif k == 'print': fx.add(paper(0.9, 0.22), at - 0.1, 0.018, -0.3); fx.add(thud(0.6, int(at * 10), 150), at, 0.020, -0.3)
    elif k in ('hdr', 'name', 'title', 'end'): fx.add(whoosh(0.5, 0.5), at - 0.1, 0.0045)
    elif k == 'chip': fx.add(click(0.7, 0.02, 1200, 5000), at + 0.05, 0.0045, -0.2)
fx.y = reverb(fx.y, 1.3, 0.13, seed=7)
fx.y *= env_pts([(0, 0.85), (4.0, 0.85), (4.3, 1.5), (6.6, 1.5), (6.8, 1.05), (11.2, 1.05), (11.25, 0.85), (13.2, 0.8), (13.5, 1.2), (18.0, 1.1), (19.8, 1.2), (20.9, 1.2), (20.93, 0.75), (21.9, 0.7), (23.2, 1.0), (24.3, 1.7), (25.3, 2.2), (33.6, 2.2), (36.9, 2.0), (37.0, 1.3), (37.5, 1.3), (37.7, 2.0), (46.0, 1.9), (47.5, 1.3), (50, 1.2)])

# ================= MUSIC =================
music = np.zeros((2, N))
def put(x, at, gain=1.0, pan=0.0, bus=None):
    bus = music if bus is None else bus
    i = int(round(at * SR)); st = pan_st(x, pan) if x.ndim == 1 else x
    if i < 0: st = st[:, -i:]; i = 0
    L = min(st.shape[1], N - i)
    if L > 0: bus[:, i:i + L] += gain * st[:, :L]
def slide(f, dur, bend):   # frequency track: scoop up into the note by `bend` semitones
    t = tt(int(dur * SR)); return f * 2 ** (-bend * np.exp(-t / 0.05) / 12)
def clarinet(f, dur, vel=0.2, bend=0.0, wob=0.0):   # odd harmonics, a breathy edge; `wob` makes it tipsy
    n = int((dur + 0.08) * SR); t = tt(n); ff = np.interp(np.arange(n), np.arange(int(dur * SR)), slide(f, dur, bend)) * (1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.25) + wob * np.sin(2 * np.pi * 1.7 * t + 0.8))
    ph = 2 * np.pi * np.cumsum(ff) / SR; x = np.sin(ph) + 0.08 * np.sin(2 * ph) + 0.42 * np.sin(3 * ph) + 0.05 * np.sin(4 * ph) + 0.18 * np.sin(5 * ph) + 0.07 * np.sin(7 * ph) + 0.03 * filt(nz(n), 1500, 6000)
    return vel * norm(filt(x, 90, 4200, 2)) * np.minimum(1, t / 0.022) * np.clip((dur + 0.08 - t) / 0.08, 0, 1)
def bassoon(f, dur, vel=0.25):
    n = int((dur + 0.06) * SR); t = tt(n); ph = 2 * np.pi * f * np.cumsum(1 + 0.004 * np.sin(2 * np.pi * 5 * t)) / SR
    x = 0.7 * np.sin(ph) + np.sin(2 * ph) + 0.9 * np.sin(3 * ph) + 0.55 * np.sin(4 * ph) + 0.35 * np.sin(5 * ph) + 0.2 * np.sin(6 * ph) + 0.12 * np.sin(8 * ph)
    return vel * norm(filt(x, 60, 1900, 2)) * np.minimum(1, t / 0.018) * np.clip((dur + 0.06 - t) / 0.06, 0, 1)
def tremolo(notes, dur, vel=0.2, rate=11, bright=1700, att=0.3, rel=0.3): x = strings(notes, dur, vel, att, rel, bright); return x * (0.62 + 0.38 * np.sin(2 * np.pi * rate * tt(len(x))))
def bdrum(vel=1.0):
    n = int(0.6 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(52 * (1 + 1.2 * np.exp(-t * 30))) / SR) * np.exp(-t * 7) + 0.2 * filt(nz(n), 50, 400) * np.exp(-t * 30))
def stab(notes, vel=0.2, dur=0.2, bright=2400): return brass(notes, dur, vel, 0.01, 0.1, bright, 0.0)
def pno(nm, at, dur=2.2, vel=0.4, pan=0.05): put(piano(hz(nm), dur, vel), at, 1.0, pan)
def cello(nm, at, dur, vel=0.3, pan=-0.2): put(strings([nm], dur, vel, 0.12, 0.35, 1300, 0.005), at, 1.0, pan)
def line(seq, fn, **k):
    for nm, at, d in seq: fn(nm, at, d, **k)
def ost(notes, t0, t1, step, vel, rise=0.0, bright=1500):   # a driving low-string figure
    j = 0
    while t0 + j * step < t1 - 0.01: put(strings([notes[j % len(notes)]], step * 1.15, (vel + rise * j * step / (t1 - t0)) * (1.25 if j % 4 == 0 else 0.9), 0.02, step * 0.5, bright), t0 + j * step, 1.0, -0.15); j += 1
# 1-2: D minor under a held breath; both flashes land on a hit a semitone apart
put(tremolo(['D2', 'A2', 'D3', 'F3'], 1.10, 0.24, 11, 1500, 0.25, 0.04), 0.0); put(timp(hz('D2'), 0.4, 0.8), 0.05); put(timp(hz('D2'), 0.5, 0.8), 0.56); put(riser(1.0, 0.16), 0.06)
put(brass(['D2', 'A2', 'D3', 'F3', 'A3'], 1.1, 0.34, 0.02, 0.6, 1900), 1.12); put(timp(hz('D2'), 0.9, 1.4), 1.12); put(tremolo(['D4', 'F4', 'A4'], 1.05, 0.12, 12, 2200, 0.1, 0.1), 1.15, 1.0, 0.2)
put(brass(['Eb2', 'Bb2', 'Eb3', 'Gb3', 'Bb3'], 1.6, 0.38, 0.02, 1.0, 2000), 2.28); put(timp(hz('Eb2'), 1.0, 1.6), 2.28); put(tremolo(['Eb4', 'Gb4', 'Bb4'], 1.7, 0.12, 12, 2200, 0.1, 1.2), 2.3, 1.0, 0.2)
# 3: his name: piano alone over a low fifth
put(strings(['D2', 'A2', 'F3'], 2.9, 0.20, 0.5, 0.8, 1000), 4.05); line([('A4', 4.3, 1.8), ('D5', 4.78, 1.8), ('F5', 5.26, 1.8), ('E5', 5.74, 2.0), ('A4', 6.22, 2.0)], pno, vel=0.42); pno('D3', 4.3, 2.6, 0.32); pno('C3', 5.74, 2.0, 0.3)
# 4-5: a figure that will not settle, climbing to the flash
ost(['D2', 'D2', 'A2', 'D2', 'F2', 'D2', 'A2', 'C3'], 6.75, 11.25, 0.25, 0.20, 0.20); put(strings(['A3', 'D4'], 2.6, 0.15, 0.7, 0.6, 1800), 6.8, 1.0, 0.25); put(strings(['Bb3', 'D4', 'F4'], 1.9, 0.17, 0.4, 0.3, 2000), 9.25, 1.0, 0.25)
line([('D4', 7.0, .9), ('F4', 7.75, .8), ('E4', 8.25, .5), ('A3', 8.75, .7)], lambda nm, at, d: put(horn(hz(nm), d, 0.15), at, 1.0, 0.15)); put(tremolo(['D4', 'Eb4', 'A4'], 1.55, 0.20, 13, 2600, 0.9, 0.03), 9.72, 1.0, 0.1); put(riser(1.45, 0.24), 9.83)
for j, at in enumerate([9.25, 9.75, 10.25, 10.5, 10.75, 11.0]): put(timp(hz('D2'), 0.35 + 0.08 * j, 0.7), at)
# 6: nothing but a low cluster while the light burns, then the full weight as the wave arrives
put(pad(['D1', 'A1'], 1.6, 0.30, 0.3, 0.5), 11.45); put(tremolo(['A4', 'Bb4'], 1.3, 0.07, 14, 4200, 0.8, 0.1), 11.5, 1.0, 0.3)
put(brass(['D1', 'D2', 'Ab2', 'D3', 'F3'], 1.5, 0.42, 0.03, 0.9, 1700), 12.84); put(timp(hz('D2'), 1.0, 1.8), 12.84); put(cymbal(0.45, 2.0), 12.84, 1.0, 0.2)
# 7: a solo cello over almost nothing
put(strings(['D2', 'A2'], 2.6, 0.18, 0.5, 0.7, 800), 13.3); put(pad(['D3', 'F3'], 2.5, 0.12, 0.6, 0.8), 13.35); line([('F3', 13.55, .8), ('E3', 14.2, .5), ('D3', 14.6, .6), ('A3', 15.05, .7)], cello, vel=0.34)
# 8: the way home: the wheels carry it, the harmony opens a little
ost(['G2', 'D3', 'G3', 'D3'], 15.5, 16.7, 0.1667, 0.18, 0.02, 1700); ost(['Bb2', 'F3', 'Bb3', 'F3'], 16.7, 17.9, 0.1667, 0.20, 0.03, 1700); put(strings(['Bb3', 'D4', 'G4'], 1.35, 0.17, 0.3, 0.4, 2100), 15.5, 1.0, 0.2); put(strings(['D4', 'F4', 'Bb4'], 1.35, 0.19, 0.3, 0.4, 2300), 16.68, 1.0, 0.2)
line([('D5', 15.7, 1.2), ('G5', 16.1, 1.2), ('F5', 16.72, 1.4), ('D5', 17.3, 1.4)], pno, vel=0.32)
# 9-10: three beats for three days, then the same climb, shorter
put(tremolo(['A2', 'E3', 'G3', 'Bb3'], 3.0, 0.20, 10, 1500, 0.3, 0.03), 17.95); put(strings(['A1', 'A2'], 3.0, 0.20, 0.2, 0.05, 900), 17.95); put(horn(hz('A3'), 0.9, 0.16), 19.1); put(horn(hz('Bb3'), 0.9, 0.18), 19.95)
ost(['A2', 'A2', 'Bb2', 'A2'], 19.85, 20.9, 0.125, 0.18, 0.16, 1900); put(riser(1.15, 0.24), 19.77); put(tremolo(['C#4', 'G4', 'Bb4'], 1.05, 0.19, 14, 2800, 0.5, 0.03), 19.87, 1.0, 0.2)
put(brass(['Eb1', 'Eb2', 'A2', 'Eb3', 'Gb3'], 1.6, 0.44, 0.02, 1.0, 1900), 21.03); put(timp(hz('Eb2'), 1.0, 1.8), 21.03); put(cymbal(0.5, 2.0), 21.03, 1.0, -0.2)
# 11: the cloud: slow low brass, no tune
put(brass(['D2', 'A2', 'D3'], 1.7, 0.26, 0.25, 0.7, 1000), 21.75); put(strings(['D2', 'A2', 'F3', 'A3'], 1.9, 0.20, 0.3, 0.8, 1300), 21.7); put(horn(hz('F4'), 1.1, 0.13), 22.2, 1.0, 0.2)
# 12: one piano line in the dust
put(pad(['D3', 'A3'], 2.4, 0.13, 0.4, 0.9), 23.2); line([('D5', 23.4, 1.8), ('F5', 23.9, 1.8), ('A4', 24.4, 1.8), ('C5', 24.9, 2.2)], pno, vel=0.38); pno('D3', 23.4, 2.4, 0.28); pno('Bb2', 24.4, 2.4, 0.28); put(strings(['Bb2', 'F3', 'D4'], 1.3, 0.13, 0.6, 0.5, 1300), 24.4, 1.0, 0.2)
# 13-17: F major, from the piano outwards
def arp(notes, t0, step, vel=0.26):
    for j, nm in enumerate(notes): pno(nm, t0 + j * step, 1.9, vel * (1.15 if j == 0 else 0.9), -0.1)
PROG = [(25.4, 1.28, ['F2', 'C3', 'A3', 'C4'], ['F3', 'A3', 'C4', 'A3']), (26.68, 1.06, ['Bb1', 'F3', 'Bb3', 'D4'], ['Bb2', 'F3', 'D4', 'F3']), (27.74, 1.06, ['C2', 'G3', 'Bb3', 'E4'], ['C3', 'G3', 'E4', 'G3']),
        (28.8, 1.15, ['D2', 'A3', 'C4', 'F4'], ['D3', 'A3', 'F4', 'A3']), (29.95, 1.15, ['Bb1', 'F3', 'A3', 'D4'], ['Bb2', 'F3', 'D4', 'F3']), (31.1, 1.25, ['G2', 'Bb3', 'D4', 'G4'], ['G2', 'D3', 'Bb3', 'D3']), (32.35, 1.25, ['A1', 'A3', 'C#4', 'G4'], ['A2', 'E3', 'C#4', 'E3']),
        (33.6, 1.34, ['D2', 'A3', 'D4', 'F4'], ['D3', 'A3', 'F4', 'A3']), (34.94, 1.34, ['Bb1', 'F3', 'Bb3', 'D4'], ['Bb2', 'F3', 'D4', 'F3']), (36.28, 1.34, ['F2', 'A3', 'C4', 'F4'], ['F3', 'C4', 'A4', 'C4']), (37.62, 1.33, ['C2', 'G3', 'C4', 'E4'], ['C3', 'G3', 'E4', 'G3'])]
for i, (t0, d, ch, ar) in enumerate(PROG): put(strings(ch, d + 0.35, 0.15 + 0.009 * i, 0.22, 0.4, 1500 + 60 * i), t0 - 0.05, 1.0, 0.1); arp(ar, t0, d / 4)
line([('C5', 25.45, 1.5), ('A4', 26.1, 1.4), ('D5', 26.7, 1.5), ('F5', 27.23, 1.4), ('E5', 27.76, 1.6), ('C5', 28.3, 1.4), ('F5', 28.85, 1.8), ('E5', 29.4, 1.2), ('D5', 29.97, 1.8), ('A4', 30.6, 1.4), ('Bb4', 31.12, 1.6), ('D5', 31.75, 1.6), ('E5', 32.37, 1.8), ('C#5', 33.0, 1.4)], pno, vel=0.36)
line([('F4', 33.6, 1.3), ('D4', 34.94, 0.7), ('F4', 35.61, 0.7), ('A4', 36.28, 1.3), ('G4', 37.62, 1.35)], lambda nm, at, d: put(horn(hz(nm), d, 0.13), at, 1.0, 0.2)); line([('A5', 37.12, 1.8), ('G5', 37.72, 1.8), ('E5', 38.3, 1.6)], pno, vel=0.3)
# 18: the river: the bell, and the opening piano line remembered
put(bigben(146.8, 4.5), 38.95, 0.30, -0.3); put(strings(['D2', 'A2', 'F3', 'A3'], 1.95, 0.17, 0.4, 0.5, 1100), 38.95); put(strings(['Bb1', 'F3', 'D4'], 1.9, 0.18, 0.3, 0.5, 1200), 40.7); line([('A4', 39.1, 1.8), ('D5', 39.6, 1.8), ('F5', 40.1, 1.8), ('E5', 40.75, 2.0), ('D5', 41.35, 2.0), ('C5', 41.9, 1.6)], pno, vel=0.32); pno('D3', 39.1, 2.4, 0.26); pno('Bb2', 40.75, 2.4, 0.26)
# 19: the last page
for t0, d, ch, ar in [(42.4, 1.3, ['Bb1', 'F3', 'Bb3', 'D4', 'F4'], ['Bb2', 'F3', 'D4', 'F3']), (43.7, 1.3, ['C2', 'G3', 'C4', 'E4', 'G4'], ['C3', 'G3', 'E4', 'G3']), (45.0, 1.35, ['D2', 'A3', 'D4', 'F4', 'A4'], ['D3', 'A3', 'F4', 'A3'])]: put(strings(ch, d + 0.4, 0.24, 0.25, 0.45, 2100), t0 - 0.05, 1.0, 0.1); arp(ar, t0, d / 4, 0.28)
line([('D5', 42.45, 1.6), ('F5', 43.05, 1.6), ('G5', 43.72, 1.8), ('E5', 44.38, 1.6), ('A5', 45.02, 1.9), ('F5', 45.7, 1.6)], pno, vel=0.38)
put(strings(['F2', 'C3', 'A3', 'C4', 'F4'], 3.65, 0.26, 0.4, 1.5, 1900), 46.35, 1.0, 0.1); put(strings(['A4', 'C5'], 3.5, 0.10, 0.7, 1.5, 2600), 46.5, 1.0, 0.3); pno('F2', 46.38, 3.4, 0.34); line([('F4', 46.45, 3.0), ('A4', 46.75, 3.0), ('C5', 47.05, 2.8), ('F5', 47.4, 2.5)], pno, vel=0.34); put(horn(hz('C4'), 1.8, 0.10), 46.4, 1.0, -0.2); put(bell(hz('F5'), 2.4, 0.08), 47.9, 1.0, 0.3)
music = reverb(music, 2.2, 0.24, seed=5)
# automation: ride the thin places up so every scene keeps a bed under the voice, and let the last chord open once the voice is done
music *= env_pts([(0, 1.1), (6.6, 1.0), (7.0, 1.7), (9.0, 1.6), (10.0, 1.1), (12.6, 1.0), (13.3, 1.2), (13.7, 1.9), (15.4, 2.0), (15.7, 1.15), (17.9, 1.1), (18.15, 2.3), (19.6, 2.2), (20.0, 1.4), (20.9, 1.2), (21.6, 1.2), (22.1, 2.0), (23.1, 2.0), (23.5, 1.4), (24.4, 1.1), (33.5, 1.0), (33.9, 1.3), (38.6, 1.15), (39.2, 1.1), (42.2, 1.1), (45.8, 1.05), (46.6, 1.35), (48.0, 1.9), (50.0, 2.2)])

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
OUT = [(0, 1.05, 1), (2.0, 2.22, .5), (6.75, 11.27, 1), (17.95, 19.85, 1), (26.7, 28.8, .8), (42.4, 50.2, .9)]
bed(air(70, 650), OUT, 0.0052, -0.35); bed(air(90, 900), OUT, 0.0048, 0.35)
CIC = [(-0.3, 1.06, .8), (6.75, 11.27, .8), (15.5, 17.95, .45), (17.95, 19.85, 1), (25.4, 26.7, 1)]
bed(cicadas(DUR, 41)[:N], CIC, 0.0040, -0.45); bed(cicadas(DUR, 42, 4600)[:N], CIC, 0.0034, 0.45)
WIND = [(13.35, 15.6, 1), (21.75, 25.4, .7)]; bed(norm(air(120, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * T))), WIND, 0.012, -0.3); bed(air(60, 420), WIND, 0.010, 0.3)
IN = [(4.2, 6.75, 1), (19.85, 20.93, 1), (28.8, 31.1, .8), (31.1, 33.6, 1), (33.6, 38.95, 1)]; bed(room(DUR, 34)[:N], IN, 0.0050)
bed(murmur(DUR, 1.0, 35, 7)[:N], [(31.1, 33.6, .35), (33.6, 38.95, .8)], 0.0040, 0.35)
bed(crickets(DUR, 1.0, 36)[:N], [(38.95, 42.5, 1)], 0.0030, -0.4); bed(air(160, 1100), [(38.95, 42.5, 1)], 0.0060, 0.2); bed(murmur(DUR, 1.0, 37, 8)[:N], [(38.95, 42.5, .6)], 0.0030, 0.4)
amb = reverb(amb, 1.4, 0.15, seed=9)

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
fx.y *= 2.5; amb *= 3.0
mix = np.stack([voice, voice]) * 0.95 + music * music_g * (1 - 0.38 * duckv) + fx.y * (1 - 0.42 * duckv) + amb * (1 - 0.25 * duckv)
fo = int(1.0 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')

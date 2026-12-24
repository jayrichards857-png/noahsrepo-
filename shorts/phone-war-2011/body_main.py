# ================= THE BILLION-DOLLAR PHONE WAR: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music, no real ringtones.
# The score is original: two phones arguing. One five-note figure is played by a soft wooden "phone" tone (left) and answered, copied,
# by a brighter electronic one (right), over a courtroom pulse of low strings, pizzicato and drums. It opens as a stand-off, copies itself
# while the phones are compared, goes round the world, lands on the billion, sinks and turns solemn for the Supreme Court, has to work
# everything out again in 2018, and at the settlement the two phones finally play the figure together, in the major.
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
# ---- 1. hook: two phones held up to you ----
for at, p in [(0.04, -.4), (0.14, .4)]: fx.add(swish(1.0, 0.24, 3), at, 0.026, p)
fx.add(buzz(0.32), 0.30, 0.014, -0.35); fx.add(buzz(0.32), 0.95, 0.014, 0.35); fx.add(fade(murmur(2.0, 1.0, 13, 8), 0.2, 0.2), 0.0, 0.008)
# ---- 2. war: they charge, the phones cross like swords, paper everywhere ----
for j in range(6): fx.add(boot(1.0, 10 + j), 2.06 + 0.125 * j, 0.022, -0.4 + 0.8 * (j % 2))
fx.add(clink(1.0, 20), 2.78, 0.030); fx.add(thud(1.0, 21, 120), 2.78, 0.036); flutter(2.8, 9, 0.17, 0.012, 5)
fx.add(fade(crowd(2.0, 1.0, 22, 1.0), 0.1, 0.5), 2.72, 0.014)
for at, p in [(3.02, .6), (3.34, -.6), (3.9, .3), (4.35, -.3)]: fx.add(shutter(1.0), at, 0.012, p)
# ---- 3. the promenade ----
fx.add(fade(murmur(1.5, 1.0, 23, 10), 0.2, 0.2), 4.92, 0.014, -0.2); steps(5.0, 4, 0.33, 0.010, 0.5, boot, 24)
# ---- 4. filed: the stamp ----
fx.add(paper(0.9, 0.3), 6.3, 0.012, -0.2); fx.add(stampx(1.0), 6.74, 0.060); fx.add(silk(0.3, 1.0, 25), 7.05, 0.010); fx.add(paper(0.8, 0.3), 7.5, 0.008, 0.3)
# ---- 5. compared: each matching part lights up ----
for at, p in [(8.0, -.3), (8.08, .3)]: fx.add(tap(1.0), at, 0.022, p)
# ---- 6. laid over the patent drawing ----
fx.add(swish(0.9, 0.4, 26), 10.15, 0.016, 0.2); fx.add(tap(1.0), 10.62, 0.040); fx.add(paper(0.7, 0.3), 9.98, 0.010)
# ---- 7. Seoul: the folder hits the table ----
fx.add(swish(1.0, 0.24, 27), 12.42, 0.024); fx.add(thud(1.0, 28, 85), 12.62, 0.062); fx.add(tap(1.0), 12.62, 0.030); flutter(12.68, 6, 0.09, 0.014, 9)
# ---- 8. the map ----
for at, p in [(13.62, -.2), (13.95, .2), (14.2, .3), (14.66, -.1), (14.86, -.3), (15.02, -.2), (15.18, .0), (15.34, -.2), (16.16, .4), (16.42, -.4)]: fx.add(tap(1.0), at, 0.032, p)
for at in (14.35, 15.5): fx.add(swish(0.9, 0.45, 30), at, 0.012)
# ---- 9. the jury ----
fx.add(creak(0.35, 1.0, 230, 31), 18.0, 0.014, 0.2); fx.add(silk(0.4, 1.0, 32), 18.05, 0.012); fx.add(paper(0.8, 0.3), 18.45, 0.012, 0.1)
# ---- 10. the verdict ----
fx.add(fade(filt(crowd(1.3, 1.0, 33, 1.05), 200, 2600), 0.05, 0.5), 19.5, 0.022); fx.add(swish(0.9, 0.3, 34), 20.1, 0.012); fx.add(thud(0.8, 35, 140), 20.45, 0.016, 0.3)
# ---- 11. the front page ----
fx.add(swish(1.0, 0.24, 36), 21.0, 0.018); fx.add(thud(1.0, 37, 95), 21.24, 0.050); fx.add(paper(1.0, 0.4), 21.24, 0.018)
for at, p in [(21.5, .5), (21.85, -.5), (22.4, .3)]: fx.add(shutter(1.0), at, 0.009, p)
# ---- 12. the corridor: carts of paper ----
fx.add(wheels(1.9), 23.2, 0.014, 0.3)
for j, at in enumerate(walk_steps(23.2, 0.62, 0.36, 23.3, 25.1)): fx.add(soft(0.9, 40 + j), at, 0.020, -0.1 + 0.2 * (j % 2))
# ---- 13. the Supreme Court steps ----
fx.add(fade(murmur(3.0, 1.0, 45, 10), 0.3, 0.3), 25.1, 0.013); steps(25.3, 8, 0.32, 0.012, 0.3, boot, 46)
for at, p in [(25.7, -.5), (26.3, .5), (26.75, -.2), (27.5, .4)]: fx.add(shutter(1.0), at, 0.012, p)
fx.add(silk(0.4, 1.0, 47), 28.2, 0.010); fx.add(paper(0.7, 0.3), 28.7, 0.008, 0.4)
# ---- 14. the phone comes apart ----
for j in range(5): fx.add(click(1.0, 0.02, 900, 6000), 29.52 + 0.12 * j, 0.016, -0.5 + 0.25 * j); fx.add(tap(0.8), 29.54 + 0.12 * j, 0.014, -0.5 + 0.25 * j)
fx.add(swish(1.0, 0.45, 48), 29.55, 0.018); fx.add(swish(0.9, 0.4, 49), 30.75, 0.018, -0.3); fx.add(click(1.0, 0.02, 900, 6000), 31.13, 0.016, -0.3)
# ---- 15. a second jury votes, hand by hand ----
for n in range(8): fx.add(silk(0.2, 1.0, 50 + n), 32.75 + 0.13 * n, 0.012, -0.5 + 0.14 * n)
fx.add(fade(murmur(2.0, 1.0, 58, 5), 0.2, 0.3), 32.2, 0.009)
# ---- 16. the new number, and the gavel ----
fx.add(fade(filt(crowd(1.1, 1.0, 59, 1.05), 200, 2400), 0.05, 0.6), 35.7, 0.014)
for at in (36.98, 37.36): fx.add(gavel(1.0), at, 0.062)
fx.add(swish(0.8, 0.2, 60), 36.82, 0.014)
# ---- 17. seven years of boxes ----
for j, at in enumerate(walk_steps(38.1, 0.62, 0.36, 38.2, 39.95)): fx.add(soft(0.9, 70 + j), at, 0.022, -0.1 + 0.2 * (j % 2))
fx.add(wheels(1.2, 1.0, 71), 38.5, 0.008, 0.5)
# ---- 18. the handshake ----
fx.add(silk(0.3, 1.0, 72), 40.6, 0.012); fx.add(tap(0.7), 40.9, 0.024); fx.add(claps(1.8), 41.1, 0.013)
# ---- 19. back outside; lights out ----
fx.add(fade(murmur(2.5, 1.0, 73, 10), 0.2, 0.3), 42.95, 0.013); fx.add(silk(0.3, 1.0, 74), 43.2, 0.012, 0.2); steps(43.0, 7, 0.34, 0.009, -0.5, boot, 75)
for at, p in [(45.62, -.3), (45.74, .3)]: fx.add(tap(1.0), at, 0.022, p)
fx.add(click(1.0, 0.03, 500, 4500), 47.2, 0.030, 0.4)
# ---- the graphics: soft interface ticks ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.010, 1500, 6000), at, 0.009, -0.4)
    elif k in ('hdr', 'chip'): fx.add(tap(0.6), at, 0.007)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.3), (48.4, 1.3)]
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
# ---- hook: one phone, then the other; low strings lean in ----
fig(0.04, wood, vel=0.30, pan=-0.45); fig(0.98, chip, vel=0.24, pan=0.45); st(['E2', 'B2'], 0.0, 1.95, 0.22, 0.04, 0.12, 1200); put(boom(1.6, 0.36), 0.02)
pulse(0.04, 2.0, ['E2', 'C2'], 0.20, 700, hats=0.03); put(riser(0.75, 0.10), 2.02)
# ---- war: drums under the charge, a brass blow where the phones meet ----
for j, at in enumerate([2.05, 2.18, 2.30, 2.42, 2.55, 2.66]): put(tom(0.22 + 0.04 * j, 90 + 12 * (j % 3)), at, 1.0, -0.4 + 0.16 * j)
put(brass(['E2', 'B2', 'E3', 'G3'], 1.0, 0.30, 0.02, 0.4, 2400), 2.78); put(boom(1.8, 0.50), 2.78); put(cymbal(0.12), 2.78)
pulse(3.03, 4.95, ['E2', 'C2'], 0.26, 1100, dr=1.0); st(['E3', 'G3', 'B3'], 3.03, 0.95, 0.20, 0.03, 0.1, 2200); st(['E3', 'G3', 'C4'], 4.03, 0.88, 0.20, 0.03, 0.1, 2200)
fig(3.53, wood, vel=0.24, pan=-0.4); fig(4.15, chip, vel=0.20, pan=0.4, tr=-4)
# ---- 2011: a lighter step; then the stamp ----
pulse(5.0, 6.7, ['E2', 'G2'], 0.17, 800, hats=0.045)
for j, nm in enumerate(['E3', 'B3', 'G3', 'B3', 'D4', 'B3']): put(pizz(hz(nm), 0.24), 5.0 + 0.25 * j, 1.0, -0.25)
put(boom(1.3, 0.34), 6.74); st(['C2', 'G2', 'E3'], 6.74, 1.15, 0.22, 0.02, 0.2, 1500); pulse(6.99, 7.95, ['C2'], 0.18, 800, hats=0.04)
# ---- copied: phone A plays the figure, phone B plays it back a moment later, note for note ----
pulse(7.95, 11.95, ['A1', 'A1', 'B1', 'B1'], 0.18, 850, hats=0.05); st(['A2', 'E3', 'C4'], 7.95, 1.9, 0.14, 0.1, 0.2); st(['B2', 'F#3', 'D#4'], 9.95, 1.95, 0.15, 0.1, 0.1)
for j, tr in enumerate([0, 5, 7]): fig(8.0 + 1.25 * j, wood, vel=0.24, pan=-0.5, tr=tr - 12); fig(8.125 + 1.25 * j, chip, vel=0.15, pan=0.5, tr=tr - 12)
for at, p in [(8.42, 0), (8.92, 0), (9.42, 0), (10.62, 0)]: put(celesta(hz('B5') if at < 10 else hz('D#6'), 0.9, 0.13), at, 1.0, p)
put(riser(0.5, 0.08), 11.55)
# ---- Seoul: the answer, a third higher and harder ----
st(['G2', 'D3', 'Bb3'], 12.03, 0.5, 0.18, 0.05, 0.08); put(brass(['G2', 'D3', 'G3', 'Bb3'], 0.8, 0.28, 0.02, 0.35, 2200), 12.62); put(boom(1.4, 0.40), 12.62)
fig(12.70, chip, vel=0.24, pan=0.3, tr=3)
# ---- round the world: the pulse runs, the harmony climbs a pin at a time ----
pulse(13.5, 17.1, ['G2', 'A2', 'Bb2', 'C2'], 0.24, 1100, dr=0.7, hats=0.06)
for j, at in enumerate([13.62, 13.95, 14.2, 14.66, 14.86, 15.02, 15.18, 15.34, 16.16, 16.42]): put((wood if j % 2 else chip)(hz(['G4', 'Bb4', 'C5', 'D5', 'Eb5', 'F5', 'G5', 'A5', 'Bb5', 'D6'][j]), vel=0.20), at, 1.0, -0.4 + 0.8 * (j % 2))
st(['G2', 'D3', 'G3'], 13.5, 1.9, 0.14, 0.2, 0.1); st(['Bb2', 'F3', 'D4'], 15.5, 1.0, 0.16, 0.1, 0.1); st(['C3', 'G3', 'Eb4'], 16.5, 0.55, 0.18, 0.05, 0.05)
# ---- the jury: everything stops but a heartbeat ----
for at in (17.2, 17.36, 17.95, 18.11, 18.70, 18.86): put(kick(0.30), at)
put(tremolo(['E3', 'B3', 'F4'], 2.0, 0.13, 11, 1700, 1.2, 0.08), 17.2); st(['E2'], 17.2, 1.95, 0.18, 0.3, 0.1, 800); put(riser(0.8, 0.10), 18.68)
# ---- the verdict; the billion lands ----
put(brass(['C2', 'G2', 'E3', 'G3', 'C4'], 1.0, 0.28, 0.03, 0.4, 2400), 19.50); put(boom(1.4, 0.36), 19.50); pulse(19.5, 20.85, ['C2', 'D2'], 0.22, 1100, dr=0.8); fig(20.0, wood, ['E5', 'G5', 'C5', 'G5', 'E5'], vel=0.22, pan=-0.3)
put(rev_cymbal(0.7, 0.12), 20.52); put(brass(['A1', 'E2', 'A2', 'C#3', 'E3'], 1.5, 0.34, 0.02, 0.6, 2600), 21.24); put(boom(2.4, 0.62), 21.24); put(cymbal(0.15), 21.24); st(['A2', 'E3', 'C#4', 'E4'], 21.24, 1.75, 0.22, 0.03, 0.25, 2200)
# ---- not over: the air goes out; a bassoon shrugs; it starts walking again ----
line([('E3', 23.25, .22), ('D3', 23.5, .22), ('C3', 23.75, .22), ('B2', 24.0, .5)], lambda nm, at, d: put(bassoon(hz(nm), d, 0.22), at, 1.0, 0.2))
pulse(24.24, 25.1, ['E2'], 0.18, 800, hats=0.04); st(['E2', 'B2', 'G3'], 23.2, 1.85, 0.12, 0.3, 0.2)
# ---- the Supreme Court: broad and grave ----
for at, ch, d in [(25.12, ['E2', 'B2', 'G3', 'E4'], .98), (26.12, ['C2', 'G2', 'E3', 'E4'], .98), (27.12, ['G2', 'D3', 'B3', 'G4'], .55), (27.68, ['D2', 'A2', 'F#3', 'A4'], .45), (28.14, ['E2', 'B2', 'E3', 'G4'], 1.2)]: st(ch, at, d, 0.24, 0.10, 0.22, 1700); put(timp(hz(ch[0]), 0.26), at)
line([('B3', 25.2, .85), ('C4', 26.12, .5), ('D4', 26.62, .45), ('G4', 27.12, .52), ('F#4', 27.68, .42), ('E4', 28.14, 1.1)], lambda nm, at, d: put(horn(hz(nm), d + 0.12, 0.24), at, 1.0, -0.15))
# ---- taken apart: the figure in pieces, one note for each layer ----
for j, nm in enumerate(['E5', 'G5', 'B5', 'F#5', 'D6']): put(celesta(hz(nm), 1.0, 0.18), 29.52 + 0.12 * j, 1.0, -0.5 + 0.25 * j)
pulse(29.5, 32.1, ['C2', 'C2', 'B1'], 0.16, 700, hats=0.035); st(['C3', 'G3', 'B3'], 29.45, 1.3, 0.14, 0.15, 0.2); st(['B2', 'F#3', 'A3'], 30.75, 1.35, 0.15, 0.15, 0.15); put(wood(hz('D#5'), 1.2, 0.26), 31.13, 1.0, -0.2)
for j, nm in enumerate(['B3', '', 'D#4', '', 'A3', 'F#3', '', 'B3']):
    if nm: put(pizz(hz(nm), 0.20), 31.13 + 0.125 * j, 1.0, 0.25)
# ---- 2018: the same courtroom, faster; a hand on every eighth ----
pulse(32.2, 34.4, ['E2', 'G2', 'A2'], 0.22, 950, dr=0.6, hats=0.05)
for n in range(8): put(pizz(hz(['E3', 'G3', 'A3', 'B3', 'D4', 'E4', 'F#4', 'G4'][n]), 0.26), 32.75 + 0.13 * n, 1.0, -0.5 + 0.14 * n)
st(['E3', 'B3'], 32.2, 1.0, 0.13, 0.1, 0.1); st(['A2', 'E3', 'C4'], 33.3, 1.1, 0.16, 0.1, 0.1); put(riser(0.55, 0.08), 33.85)
# ---- the bars: one long climb, a shorter one; the gavel closes it ----
pulse(34.4, 36.9, ['C2', 'D2', 'D2'], 0.24, 1100, dr=0.9, hats=0.06); st(['C3', 'G3', 'E4'], 34.4, 0.95, 0.18, 0.05, 0.1, 2000); st(['D3', 'A3', 'F#4'], 35.4, 1.45, 0.20, 0.05, 0.1, 2200)
for j in range(8): put(chip(hz('D4') * 2 ** ([0, 2, 4, 7, 9, 12, 14, 16][j] / 12), vel=0.13), 34.85 + 0.1125 * j, 1.0, -0.3 + 0.08 * j)
put(brass(['D2', 'A2', 'F#3', 'A3'], 0.9, 0.24, 0.02, 0.4, 2200), 35.75); put(cymbal(0.09), 35.75)
put(brass(['G2', 'D3', 'B3'], 0.32, 0.22, 0.01, 0.12, 1800), 36.98); put(brass(['G1', 'G2', 'D3', 'G3'], 0.7, 0.28, 0.01, 0.4, 1800), 37.36); put(boom(1.4, 0.34), 37.36)
# ---- the years: tired, slower, a little fond ----
st(['E3', 'G3', 'B3'], 38.12, 0.9, 0.15, 0.3, 0.2, 1200); st(['C3', 'G3', 'E4'], 39.05, 0.95, 0.16, 0.2, 0.2, 1200)
for j, nm in enumerate(['E3', 'B3', 'E4', 'G4', 'C3', 'G3', 'D4', 'E4']): put(harp(hz(nm), 1.4, 0.24), 38.15 + 0.235 * j, 1.0, -0.2 + 0.05 * j)
# ---- settled: both phones play the figure together at last, in the major ----
MAJ = ['E5', 'G#5', 'B4', 'F#5', 'C#5']
for at, ch, d in [(40.0, ['A2', 'E3', 'C#4'], .9), (40.9, ['E2', 'B2', 'G#3', 'E4'], 1.0), (41.9, ['A2', 'E3', 'C#4', 'E4'], 1.0)]: st(ch, at, d, 0.20, 0.10, 0.25, 1700)
fig(40.9, wood, MAJ, 0.15, 0.26, -0.3); fig(40.9, chip, MAJ, 0.15, 0.17, 0.3); fig(42.0, wood, ['C#5', 'E5', 'A4', 'E5', 'B4'], 0.15, 0.24, -0.3); fig(42.0, chip, ['C#5', 'E5', 'A4', 'E5', 'B4'], 0.15, 0.16, 0.3); put(cymbal(0.07), 40.9)
# ---- all over a smartphone: the walking pulse, lighter, amused ----
pulse(42.95, 45.4, ['E2', 'A2', 'B2'], 0.18, 850, dr=0.4, hats=0.045); st(['E3', 'G#3', 'B3'], 42.95, 0.95, 0.13, 0.1, 0.1); st(['A2', 'E3', 'C#4'], 43.95, 0.95, 0.14, 0.1, 0.1); st(['B2', 'F#3', 'D#4'], 44.9, 0.6, 0.15, 0.1, 0.1)
for j, nm in enumerate(['E3', 'B3', 'G#3', 'B3', 'A3', 'E4', 'C#4', 'E4', 'B3', 'F#4']): put(pizz(hz(nm), 0.22), 42.95 + 0.25 * j, 1.0, -0.25)
# ---- end: two phones on a desk, one last question each, and the light goes out ----
st(['E2', 'B2', 'G#3', 'E4'], 45.5, 2.0, 0.22, 0.15, 0.7, 1500); put(timp(hz('E2'), 0.24), 45.5); fig(45.68, wood, MAJ, 0.16, 0.30, -0.4); fig(46.62, chip, MAJ[:4], 0.16, 0.20, 0.4, rhythm=(0, 1, 2, 4)); put(wood(hz('E4'), 1.4, 0.26), 47.45, 1.0, -0.2); put(harp(hz('E2'), 1.4, 0.28), 47.45)
music = reverb(music, 1.6, 0.16, seed=5)
MENV = [(0, 1.0), (48.4, 1.0)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
IN = [(-0.3, 2.1, 1), (6.2, 13.6, .9), (17.1, 25.2, 1), (28.0, 38.2, 1), (38.1, 43.0, 1), (45.4, 48.7, .8)]; bed(air(60, 420), IN, 0.0060, 0.2); bed(room(DUR, 34)[:N], IN, 0.0050, -0.2)
OUT = [(1.95, 6.35, 1), (25.0, 28.2, 1), (42.9, 45.6, 1)]; bed(air(70, 650), OUT, 0.0075, -0.35); bed(air(90, 1000), OUT, 0.0060, 0.35)
bed(air(110, 240), IN, 0.0018)   # the hum of office lights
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


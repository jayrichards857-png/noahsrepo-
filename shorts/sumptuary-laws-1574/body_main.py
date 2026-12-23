# ================= YOUR OUTFIT COULD GET YOU ARRESTED: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, written for instruments an Elizabethan household would have known: lute, recorder, viols, cornett, sackbut, curtal,
# tabor. One stately galliard tune in G minor is the thread. It is cut off when the law walks up, climbs a step with every rank on the
# stairs, sneaks about on plucked strings in the shop and the bedchamber, and comes home in G major at the end.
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
def clink(vel=1.0, seed=1):   # two pewter tankards meeting
    r = np.random.default_rng(seed); n = int(0.5 * SR); t = tt(n); x = sum(r.uniform(0.4, 1) * np.sin(2 * np.pi * f * r.uniform(0.98, 1.02) * t) * np.exp(-t * d) for f, d in [(1240, 16), (2110, 20), (3370, 26), (4890, 34)])
    return vel * norm(x + 0.5 * filt(r.standard_normal(n), 1200, 7000) * np.exp(-t * 120)) * np.minimum(1, t / 0.001)
def splash(vel=1.0, seed=2):
    r = np.random.default_rng(seed); n = int(0.45 * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 700, 6000) * np.exp(-t * 11) * np.minimum(1, t / 0.02))
def jingle(vel=1.0, seed=3):   # buckles, a sword hanger, armour plates
    r = np.random.default_rng(seed); n = int(0.22 * SR); t = tt(n); x = np.zeros(n)
    for k in range(5):
        i = int(r.uniform(0, 0.09) * SR); m = n - i; x[i:] += r.uniform(0.3, 1) * np.sin(2 * np.pi * r.uniform(2400, 6200) * t[:m]) * np.exp(-t[:m] * r.uniform(30, 60))
    return vel * norm(x)
def snowstep(vel=1.0, seed=4):   # a boot packing dry snow: a soft crunch with grain in it
    r = np.random.default_rng(seed); n = int(0.17 * SR); k = tt(n) / 0.17; g = filt((r.random(n) > 0.985).astype(float), None, 2500)
    return vel * norm(filt(r.standard_normal(n), 350, 3600) * (0.5 + 6 * np.abs(g)) * np.sin(np.pi * np.minimum(1, k * 1.15)) ** 1.5)
def hammer_nail(vel=1.0, seed=5):
    r = np.random.default_rng(seed); n = int(0.4 * SR); t = tt(n); x = np.sin(2 * np.pi * 2350 * t) * np.exp(-t * 38) * 0.6 + np.sin(2 * np.pi * 3710 * t) * np.exp(-t * 48) * 0.35 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * 0.9 + 0.7 * filt(r.standard_normal(n), 300, 5000) * np.exp(-t * 70)
    return vel * norm(x) * np.minimum(1, t / 0.001)
def honk(vel=1.0, seed=6, f=430):   # a goose
    r = np.random.default_rng(seed); d = r.uniform(0.16, 0.26); n = int(d * SR); t = tt(n); fr = f * (1 + 0.35 * np.sin(np.pi * t / d)) * r.uniform(0.9, 1.1); ph = np.cumsum(fr) / SR; x = 2 * (ph % 1) - 1
    return vel * norm(filt(x, 500, 2600)) * np.sin(np.pi * t / d) ** 0.7
def hoof(vel=1.0, seed=7):   # an iron shoe on cobbles
    r = np.random.default_rng(seed); n = int(0.14 * SR); t = tt(n); f = r.uniform(880, 1250); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 60) + 0.6 * np.sin(2 * np.pi * f * 1.9 * t) * np.exp(-t * 90) + 0.7 * filt(r.standard_normal(n), 300, 3500) * np.exp(-t * 80)) * np.minimum(1, t / 0.001)
def crowd(dur, vel=1.0, seed=8, up=1.0):   # many voices calling out: glottal buzz through moving vowels
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for k in range(26):
        f0 = r.uniform(120, 330) * up; a = r.uniform(-0.6, dur - 0.1); L = r.uniform(0.35, 1.1); e = np.clip((t - a) / 0.08, 0, 1) * np.clip((a + L - t) / 0.25, 0, 1)
        if e.max() <= 0: continue
        fr = f0 * (1 + 0.14 * np.sin(np.pi * np.clip((t - a) / L, 0, 1))) * (1 + 0.012 * np.sin(2 * np.pi * r.uniform(4, 7) * t)); s = 2 * ((np.cumsum(fr) / SR + r.uniform(0, 1)) % 1) - 1; F1, F2 = r.choice([(700, 1150), (520, 1700), (430, 900), (620, 1350)])
        x += (filt(s, F1 * 0.8, F1 * 1.25, 2) + 0.6 * filt(s, F2 * 0.85, F2 * 1.2, 2)) * e * r.uniform(0.3, 1)
    return vel * norm(x + 0.12 * np.abs(x).max() * filt(r.standard_normal(n), 400, 3000))
def bark(vel=1.0, seed=9):
    n = int(0.17 * SR); t = tt(n); fr = 420 * (1 + 0.6 * np.exp(-t * 30)) - 700 * t; x = 2 * ((np.cumsum(fr) / SR) % 1) - 1; return vel * norm(filt(x, 350, 2200) + 0.3 * filt(np.random.default_rng(seed).standard_normal(n), 500, 3000)) * np.sin(np.pi * t / 0.17) ** 0.6
def wind(dur, vel=1.0, seed=10, f=520):
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = filt(r.standard_normal(n), 120, 900) + 0.5 * filt(r.standard_normal(n), f * 0.92, f * 1.08, 2) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * t + seed)); return vel * norm(x) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.45 * t + seed * 2))


fx = Bus()
def fade(x, a=0.15, r=0.3): return x * seg(len(x), a, r)
def shaped(x, pts): return x * env_pts(pts, len(x))
def steps(t0, n, dt, vol, pan=0.0, fn=boot, seed=0):
    for j in range(n): fx.add(fn(1.0, seed + j), t0 + dt * j + 0.012 * hsh(j, seed), vol, pan)
def street(a, b, g=1.0, seed=300): fx.add(fade(murmur(b - a, 1.0, seed, 10), 0.3, 0.35), a, 0.010 * g, -0.2); fx.add(fade(filt(crowd(b - a, 1.0, seed + 1, 0.85), 120, 1700), 0.3, 0.35), a, 0.010 * g, 0.25)
def silk(d=0.4, v=1.0, seed=60): return rustle(d, v, seed)
# ---- 1. hook: a busy market, silk sleeves turning, boots that come straight for you and stop ----
street(0.0, 4.9, 1.15); fx.add(silk(0.5, 1.0, 61), 0.12, 0.012, -0.2); fx.add(silk(0.5, 1.0, 62), 0.62, 0.012, 0.2)
for j in range(5): fx.add(boot(1.0, 20 + j), 0.38 + 0.225 * j, 0.020 + 0.006 * j, 0.0)
for j in range(4): fx.add(boot(0.9, 30 + j), 0.62 + 0.26 * j, 0.012 + 0.003 * j, 0.45)
fx.add(boot(1.2, 40), 1.50, 0.050, 0.0); fx.add(jingle(0.9, 41), 1.52, 0.010, 0.1); fx.add(swish(0.9, 0.22, 42), 1.45, 0.020, -0.1); fx.add(thud(0.8, 43, 105), 1.80, 0.022, 0.5)
# ---- 2. poor: three pennies, a bow, a lord's velvet going by ----
for at, s in [(2.98, 50), (3.05, 51), (3.42, 52)]: fx.add(clink(0.7, s), at, 0.014, -0.15)
steps(2.85, 5, 0.37, 0.013, 0.3, boot, 53); fx.add(silk(0.7, 1.0, 63), 3.0, 0.012, 0.35); fx.add(silk(0.7, 1.0, 64), 3.9, 0.012, 0.1); fx.add(creak(0.25, 0.6, 330, 65), 3.1, 0.005, -0.4)
# ---- 3. who: the lane, passers-by, a dog ----
street(4.6, 6.6, 0.8, 310); steps(4.95, 4, 0.42, 0.012, -0.4, boot, 70); fx.add(bark(0.8, 71), 5.05, 0.007, -0.45); fx.add(silk(0.25, 0.6, 66), 5.2, 0.007, 0.1)
# ---- 4. map ----
fx.add(paper(0.8, 0.4), 6.42, 0.016)
# ---- 5. law: a drum roll, the sheet snapped open, the crowd leaning in ----
street(8.2, 10.8, 1.2, 320); fx.add(paper(1.0, 0.45), 8.42, 0.030, 0.0); fx.add(shaped(crowd(1.4, 1.0, 81, 0.8), [(0, 0), (0.2, 1), (1.4, 0)]), 9.65, 0.016, 0.1)
# ---- 6. rank: a stone hall; a rustle of better and better cloth ----
fx.add(fade(murmur(4.2, 1.0, 90, 7), 0.5, 0.5), 10.6, 0.007, 0.0)
for at, g in [(10.95, 0.6), (11.95, 0.85), (12.8, 1.0), (13.5, 1.3)]: fx.add(silk(0.55, 1.0, int(at * 10)), at, 0.012 * g, 0.0)
# ---- 7. shop: a reach, a snatch, a finger wagged ----
fx.add(creak(0.4, 0.7, 240, 100), 14.95, 0.007, 0.3); fx.add(silk(0.6, 0.7, 101), 15.5, 0.010, 0.2); fx.add(swish(1.0, 0.24, 102), 16.62, 0.030, 0.0); fx.add(silk(0.3, 1.0, 103), 16.66, 0.018, -0.1); fx.add(thud(0.8, 104, 150), 17.02, 0.026, -0.1)
for j in range(3): fx.add(swish(0.5, 0.12, 105 + j), 17.75 + 0.24 * j, 0.007, -0.2)
# ---- 8. dye: a heavy cloth drawn out of the vat ----
fx.add(splash(1.0, 110), 18.66, 0.034, 0.0); fx.add(splash(0.8, 111), 18.95, 0.018, 0.1); fx.add(shaped(crackle(1.1, 1.0, 26, 112), [(0, 0), (0.2, 1), (0.9, 1), (1.1, 0)]), 18.55, 0.012, 0.0)
for j in range(9): fx.add(splash(0.35, 113 + j), 19.05 + 0.06 * j, 0.007, -0.3 + 0.6 * hsh(j, 2))
# ---- 9. Florence: a click for every button, the notary's pen, bells far off ----
street(19.5, 23.0, 0.8, 330); fx.add(pen(2.7, 1.0, 120), 20.0, 0.008, 0.35)
for j in range(9): fx.add(click(1.0, 0.025, 900 + 60 * j, 5200), 20.1 + 0.26 * j, 0.013, -0.05); fx.add(clink(0.35, 121 + j), 20.1 + 0.26 * j, 0.004, 0.05)
for j, nm in enumerate(['G4', 'D4', 'E4', 'C4']): fx.add(bigben(hz(nm), 2.0, 1.0), 19.8 + 0.72 * j, 0.0045, 0.4)
# ---- 10. goal: hooves and halberd butts ----
for w, (g, p) in enumerate([(1.0, -0.15), (0.8, 0.25)]):
    for j in range(10): fx.add(hoof(1.0, 130 + j + 12 * w), 23.0 + 0.09 * w + 0.225 * j + 0.02 * hsh(j, w), 0.017 * g, p)
street(22.8, 25.4, 1.2, 340); fx.add(thud(1.0, 140, 90), 24.78, 0.045, 0.0); fx.add(jingle(1.0, 141), 24.8, 0.012, 0.3); fx.add(thud(0.9, 142, 100), 25.0, 0.022, -0.4)
# ---- 11. mirror: velvet, small steps, then the latch ----
fx.add(silk(0.6, 1.0, 150), 25.35, 0.014, 0.0); fx.add(silk(0.6, 1.0, 151), 26.05, 0.014, 0.1); steps(25.6, 3, 0.4, 0.008, -0.1, boot, 152); fx.add(click(1.0, 0.03, 600, 3200), 26.58, 0.022, 0.4); fx.add(creak(0.42, 1.0, 250, 153), 26.62, 0.022, 0.4)
steps(26.85, 3, 0.2, 0.024, 0.35, boot, 155); fx.add(silk(0.3, 1.0, 158), 26.97, 0.016, 0.0); fx.add(thud(0.7, 159, 110), 27.2, 0.018, -0.1)
# ---- 12. fine: a hand on the bench, ten coins ----
fx.add(thud(1.0, 160, 95), 28.5, 0.045, 0.0); fx.add(fade(murmur(2.9, 1.0, 161, 7), 0.3, 0.4), 28.45, 0.009, 0.2); fx.add(pen(2.0, 0.8, 162), 28.8, 0.006, -0.4); fx.add(silk(0.3, 0.8, 163), 29.1, 0.008, 0.3)
for j in range(10): fx.add(clink(1.0, 170 + j), 29.55 + 0.13 * j, 0.020 + 0.001 * j, 0.1); fx.add(click(0.9, 0.02, 2200 + 90 * j, 8000), 29.55 + 0.13 * j, 0.010, 0.1)
# ---- 13. truth: a man marched through a market that finds it very funny ----
street(31.2, 34.9, 1.2, 350); steps(31.5, 9, 0.36, 0.014, 0.35, boot, 180); fx.add(shaped(crowd(1.5, 1.0, 190, 1.25), [(0, 0), (0.15, 1), (0.8, 0.6), (1.5, 0)]), 32.95, 0.020, 0.2)
for j in range(6): fx.add(silk(0.2, 0.9, 191 + j), 32.2 + 0.36 * j, 0.007, 0.3)
# ---- 14. end: the whole street ----
fx.add(shaped(crowd(3.3, 1.0, 200, 1.12), [(0, 0), (0.5, 0.9), (1.8, 0.7), (3.3, 0)]), 34.6, 0.020, -0.2); fx.add(shaped(crowd(3.3, 1.0, 201, 1.0), [(0, 0), (0.5, 0.9), (1.8, 0.7), (3.3, 0)]), 34.6, 0.018, 0.3)
# ---- overlay events ----
EV = json.load(open('events.json')); nt = 0
for e in EV:
    k, at = e['kind'], e['t']
    if k == 'pin': fx.add(click(1.0, 0.03, 700, 4200), at, 0.022, -0.2 + 0.1 * (int(at * 10) % 5)); fx.add(thud(0.7, int(at * 100), 210), at, 0.018)
    elif k in ('hdr', 'title', 'end'): fx.add(whoosh(0.5, 0.5), at - 0.1, 0.0035)
    elif k == 'chip': fx.add(click(0.7, 0.02, 1200, 5000), at + 0.05, 0.0040, -0.2)
fx.y = reverb(fx.y, 1.3, 0.13, seed=7)
FXENV = [(0, 1.7), (14.6, 1.7), (15.0, 2.6), (16.5, 2.2), (17.2, 2.2), (18.4, 2.2), (18.6, 1.7), (34.5, 1.7), (35.0, 1.3), (38, 1.3)]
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
def viols(notes, dur, vel=0.2, att=0.09, rel=0.3, bright=1500): return strings(notes, dur, vel, att, rel, bright, 0.0015)
def cornett(f, dur, vel=0.2): x = brass([f], dur, vel, 0.035, min(0.18, dur * 0.35), 3000, 0.003); return x
def sackbut(notes, dur, vel=0.2): return brass(notes, dur, vel, 0.04, min(0.25, dur * 0.4), 1500, 0.002)
def curtal(f, dur, vel=0.2): return bassoon(f, dur, vel)
def oneline(seq, t0, u, fn, vel, pan=0.0, t1=99, tr=lambda n: n, octave=0, leg=0.95):
    at = t0
    for nm, k in seq:
        if at >= t1 - 0.02: break
        d = min(k * u, t1 - at)
        if nm: put(fn(hz(tr(nm)) * 2 ** octave, d * leg, vel * (1.1 if k > 1 else 0.94)), at, 1.0, pan)
        at += k * u
MAJ = lambda n: n.replace('Bb', 'B').replace('Eb', 'E').replace('F4', 'F#4').replace('F5', 'F#5')
def strum(ch, at, vel=0.12, dur=0.7, pan=-0.3):
    for j, nm in enumerate(ch): put(lute(hz(nm), dur, vel), at + 0.009 * j, 1.0, pan)
# the galliard, in quavers: LONG short LONG, long-short-short ...
Q = 0.150
GA = [('G4', 2), ('A4', 1), ('Bb4', 2), ('C5', 1), ('D5', 3), ('Bb4', 1), ('C5', 1), ('D5', 1), ('Eb5', 2), ('D5', 1), ('C5', 2), ('Bb4', 1), ('A4', 3), ('D4', 3)]
GB = [('G4', 2), ('A4', 1), ('Bb4', 1), ('C5', 1), ('D5', 1), ('F5', 2), ('Eb5', 1), ('D5', 3), ('C5', 1), ('D5', 1), ('Bb4', 1), ('A4', 2), ('F4', 1), ('G4', 6)]
HG = [['G2', 'D3', 'Bb3'], ['G2', 'D3', 'Bb3'], ['C3', 'G3', 'Eb4'], ['D3', 'A3', 'D4']]; HH = [['G2', 'D3', 'Bb3'], ['Bb2', 'F3', 'D4'], ['F2', 'C3', 'A3'], ['G2', 'D3', 'G3']]
def consort(t0, t1, chords, u=Q, vel=1.0, maj=False, drum=1.0):
    b = 0
    while t0 + 6 * u * b < t1 - 0.05:
        ch = [MAJ(c) if maj else c for c in chords[b % len(chords)]]; T0 = t0 + 6 * u * b
        for q, g in [(0, 1.0), (2, 0.5), (3, 0.8), (5, 0.55)]:
            if T0 + q * u < t1 - 0.03: strum(ch, T0 + q * u, 0.12 * g * vel, 0.55); put(tabor(0.22 * g * vel * drum, q in (2, 5), q), T0 + q * u, 1.0, 0.2)
        put(viols(ch[:2], min(6 * u * 0.95, t1 - T0), 0.17 * vel, 0.04, 0.14, 1200), T0, 1.0, 0.0); b += 1
# ---- hook: a proud little flourish; it trips over itself when the boots stop ----
oneline([('D5', 1), ('Eb5', 1), ('D5', 1), ('C5', 1), ('Bb4', 1), ('C5', 1), ('D5', 2), ('G4', 1)], 0.04, Q, recorder, 0.19, 0.2, 1.46); consort(0.04, 1.44, [['G2', 'D3', 'Bb3'], ['C3', 'G3', 'Eb4']], vel=0.95)
put(sackbut(['G2', 'D3', 'Ab3'], 0.75, 0.30), 1.50); put(field(0.55), 1.50); put(viols(['G2', 'D3'], 1.2, 0.24, 0.02, 0.5, 1000), 1.50); put(tremolo(['G3', 'Ab3'], 1.0, 0.10, 10, 1500, 0.2, 0.25), 1.7, 1.0, 0.2); put(field(0.24), 2.15)
# ---- poor: a cornett fanfare for him, a sad curtal for your three pennies ----
line([('D4', 2.70, .16), ('D4', 2.88, .10), ('G4', 3.0, .34), ('Bb4', 3.36, .16), ('A4', 3.54, .16), ('G4', 3.72, .4)], lambda nm, at, d: put(cornett(hz(nm), d, 0.15), at, 1.0, 0.3)); put(sackbut(['G2', 'D3', 'Bb3'], 1.3, 0.17), 2.7, 1.0, 0.1); put(field(0.25), 2.7); put(field(0.18), 3.36)
line([('Bb2', 3.98, .14), ('A2', 4.16, .14), ('G#2', 4.34, .30)], lambda nm, at, d: put(curtal(hz(nm), d, 0.26), at, 1.0, -0.15)); put(viols(['C#3', 'E3'], 0.5, 0.12, 0.05, 0.2, 1300), 4.3)
# ---- who: the question, on the lute ----
for j, nm in enumerate(['G3', 'D4', 'G4', 'Bb4', 'A4', 'F4', 'D4', 'A4']): put(lute(hz(nm), 1.5, 0.24), 4.75 + 0.2 * j, 1.0, -0.2 + 0.05 * j)
put(viols(['G2', 'D3', 'Bb3'], 1.6, 0.17, 0.3, 0.3, 1200), 4.72)
# ---- map: a pavan, one chord to a flag ----
for at, ch, d in [(6.42, ['Eb2', 'Bb2', 'G3', 'Bb3'], .5), (6.90, ['F2', 'C3', 'F3', 'A3'], .3), (7.18, ['G2', 'D3', 'G3', 'Bb3'], .3), (7.46, ['Bb2', 'F3', 'Bb3', 'D4'], .8)]: put(viols(ch, d + 0.1, 0.24, 0.04, 0.25, 1500), at, 1.0, 0.05); strum(ch[1:], at, 0.16, 1.2); put(field(0.16), at)
line([('G4', 6.42, .46), ('A4', 6.90, .27), ('Bb4', 7.18, .27), ('D5', 7.46, .7)], lambda nm, at, d: put(recorder(hz(nm), d, 0.17), at, 1.0, 0.2))
# ---- law: the drum of a proclamation, and one great chord on the words ----
for j in range(7): put(field(0.10 + 0.035 * j), 8.18 + 0.095 * j)
put(sackbut(['G2', 'D3', 'G3', 'Bb3'], 0.6, 0.31), 8.88); put(field(0.5), 8.88); put(sackbut(['D2', 'A2', 'D3', 'F#3'], 0.85, 0.31), 9.62); put(field(0.55), 9.62); put(viols(['D2', 'A2', 'F#3', 'A3'], 1.0, 0.25, 0.04, 0.4, 1500), 9.62); put(viols(['G2', 'D3', 'Bb3'], 0.7, 0.22, 0.04, 0.15, 1400), 8.88); put(field(0.2), 9.25); put(field(0.22), 10.1); put(field(0.16), 10.35)
# ---- rank: the tune climbs with the stairs: lute, then recorder, then cornett, then everybody ----
for j, (nm) in enumerate(['G3', 'Bb3', 'D4', 'G4', 'A3', 'C4']): put(lute(hz(nm), 1.0, 0.25), 10.66 + 0.18 * j, 1.0, -0.2)
put(viols(['G2', 'D3'], 1.0, 0.13, 0.1, 0.2, 1000), 10.66)
R = 0.165
oneline([('Bb4', 2), ('A4', 1), ('G4', 1), ('A4', 1)], 11.75, R, recorder, 0.19, 0.2); consort(11.75, 12.55, [['Bb2', 'F3', 'D4'], ['F2', 'C3', 'A3']], R, 0.85)
oneline([('D5', 2), ('C5', 1), ('Bb4', 1), ('C5', 1)], 12.55, R, cornett, 0.17, 0.2); consort(12.55, 13.36, [['Eb3', 'Bb3', 'G4'], ['F2', 'C3', 'A3']], R, 1.0); put(sackbut(['Eb2', 'Bb2', 'G3'], 0.78, 0.15), 12.55, 1.0, 0.1)
put(sackbut(['G2', 'D3', 'G3', 'B3', 'D4'], 1.25, 0.32), 13.38, 1.0, 0.1); put(viols(['G2', 'D3', 'B3', 'G4'], 1.3, 0.26, 0.05, 0.35, 2100), 13.38); put(field(0.5), 13.38); put(field(0.22), 13.88); put(field(0.28), 14.13); line([('G5', 13.38, .34), ('F#5', 13.74, .12), ('E5', 13.88, .12), ('D5', 14.02, .7)], lambda nm, at, d: put(cornett(hz(nm), d, 0.18), at, 1.0, 0.2))
# ---- shop: tiptoe; the plucked line stops dead when the velvet goes ----
S = 0.205
for j, nm in enumerate(['G2', 'Bb2', 'D3', 'Bb2', 'C3', 'Eb3', 'D3', 'A2', 'Bb2']): put(pizz(hz(nm), 0.28), 14.8 + S * j, 1.0, -0.2)
oneline([(None, 1), ('D5', 1), (None, 1), ('Bb4', 1), ('C5', 1), ('A4', 1), (None, 1), ('F#4', 1), ('G4', 1)], 14.8, S, recorder, 0.15, 0.25, leg=0.5)
n = int(0.28 * SR); t_ = tt(n); put(0.12 * norm(filt(2 * ((np.cumsum(420 * np.exp(t_ * 3.4)) / SR) % 1) - 1, 200, 3500)) * np.sin(np.pi * t_ / 0.28), 16.62, 1.0, 0.1)
put(sackbut(['C#3', 'G3'], 0.22, 0.24), 17.02); put(field(0.28), 17.02); line([('G3', 17.55, .16), ('F#3', 17.76, .16), ('F3', 17.97, .16), ('E3', 18.18, .4)], lambda nm, at, d: put(curtal(hz(nm), d, 0.20), at, 1.0, 0.1)); put(viols(['A2', 'E3'], 1.1, 0.14, 0.1, 0.2, 1100), 17.5)
# ---- dye: a shimmer of purple ----
for j, nm in enumerate(['Eb4', 'G4', 'Bb4', 'D5', 'G5', 'Bb5']): put(lute(hz(nm), 1.4, 0.18), 18.66 + 0.075 * j, 1.0, -0.4 + 0.15 * j)
put(viols(['Eb3', 'Bb3', 'D4', 'G4'], 0.95, 0.20, 0.2, 0.3, 2200), 18.62)
# ---- Florence: a quick plucked dance, one note to a button ----
F = 0.13
for j, nm in enumerate(['D5', 'C5', 'Bb4', 'C5', 'D5', 'Eb5', 'D5', 'Bb4', 'G4', 'A4', 'Bb4', 'C5', 'A4', 'F4', 'A4', 'Bb4', 'C5', 'D5', 'C5', 'Bb4', 'A4', 'G4', 'F#4', 'G4']): put(lute(hz(nm), 0.6, 0.22 if j % 2 == 0 else 0.15), 19.72 + F * j, 1.0, 0.15)
for j, ch in enumerate([['G2', 'D3', 'Bb3'], ['C3', 'G3', 'Eb4'], ['F2', 'C3', 'A3'], ['D3', 'A3', 'F#4']]): put(viols(ch, 0.76, 0.17, 0.05, 0.12, 1300), 19.72 + 0.78 * j); put(tabor(0.20, False, j), 19.72 + 0.78 * j, 1.0, 0.2); put(tabor(0.11, True, j), 20.11 + 0.78 * j, 1.0, 0.2)
# ---- goal: the galliard in full dress, over a marching drum ----
G8 = 0.128
oneline(GA, 22.92, G8, cornett, 0.17, 0.2, 25.18); oneline(GA, 22.92, G8, fiddle, 0.13, -0.2, 25.18); consort(22.92, 25.18, HG, G8, 1.1)
for j in range(3): put(sackbut(HG[j], 0.72, 0.18), 22.92 + 0.768 * j, 1.0, 0.1)
put(field(0.45), 24.78); put(sackbut(['D2', 'A2', 'D3', 'F#3'], 0.4, 0.26), 24.78)
# ---- mirror: he hums it to himself, very pleased; then the door ----
M8 = 0.15
oneline([('G4', 2), ('A4', 1), ('Bb4', 2), ('C5', 1), ('D5', 3)], 25.35, M8, recorder, 0.20, 0.15, 26.6, octave=0)
for j, nm in enumerate(['G2', 'D3', 'Bb3', 'G2', 'D3', 'Bb3', 'C3', 'G3', 'Eb4']): put(pizz(hz(nm), 0.22), 25.35 + M8 * j, 1.0, -0.2)
put(tremolo(['F#3', 'A3', 'C4'], 0.42, 0.14, 11, 1900, 0.2, 0.05), 26.6, 1.0, 0.2); put(sackbut(['D2', 'A2', 'Eb3', 'C4'], 0.8, 0.31), 27.0); put(field(0.55), 27.0); put(viols(['D2', 'A2', 'C3'], 1.4, 0.24, 0.02, 0.3, 1200), 27.0)
line([('Eb3', 27.55, .13), ('D3', 27.72, .13), ('C#3', 27.89, .13), ('C3', 28.06, .3)], lambda nm, at, d: put(curtal(hz(nm), d, 0.22), at, 1.0, 0.25))
# ---- fine: a heavy tread; the coins count themselves out over a rising bass ----
for at, ch in [(28.5, ['G2', 'D3', 'Bb3']), (29.02, ['F2', 'C3', 'A3']), (29.54, ['Eb2', 'Bb2', 'G3']), (30.06, ['D2', 'A2', 'F#3'])]: put(viols(ch, 0.5, 0.25, 0.04, 0.12, 1300), at); put(field(0.28), at); put(sackbut(ch[:2], 0.42, 0.12), at, 1.0, 0.1)
for j, nm in enumerate(['D4', 'Eb4', 'F#4', 'G4', 'A4', 'Bb4', 'C5', 'D5', 'Eb5', 'F#5']): put(pizz(hz(nm), 0.20 + 0.01 * j), 29.55 + 0.13 * j, 1.0, 0.1)
put(sackbut(['G2', 'D3', 'G3', 'Bb3'], 0.5, 0.33), 30.87); put(field(0.6), 30.87); put(viols(['G2', 'D3', 'Bb3'], 0.6, 0.25, 0.02, 0.3, 1400), 30.87)
# ---- truth: the question again; and a curtal for a very large pair of trousers ----
for j, nm in enumerate(['G3', 'D4', 'B4', 'G4', 'A4', 'D4']): put(lute(hz(nm), 1.4, 0.23), 31.4 + 0.18 * j, 1.0, -0.2)
put(viols(['G2', 'D3', 'B3'], 1.2, 0.15, 0.25, 0.3, 1300), 31.36)
T8 = 0.18
oneline([('G2', 1), (None, 1), ('B2', 1), ('D3', 1), (None, 1), ('B2', 1), ('C3', 1), ('A2', 1), ('F#2', 1), ('G2', 1), ('D2', 2)], 32.45, T8, curtal, 0.27, 0.2, leg=0.6)
for j in range(11):
    if j % 3 != 1: strum([['B3', 'D4'], ['C4', 'E4']][int(6 <= j < 9)], 32.45 + T8 * j, 0.10, 0.4)
    put(tabor(0.17 if j % 3 == 0 else 0.07, j % 3 != 0, j), 32.45 + T8 * j, 1.0, 0.2)
put(viols(['D2', 'A2', 'C4', 'F#4'], 0.45, 0.20, 0.15, 0.08, 1700), 34.28)
# ---- end: the galliard comes home in the major ----
oneline(GB, 34.74, 0.108, cornett, 0.18, 0.2, 37.8, MAJ); oneline(GB, 34.74, 0.108, fiddle, 0.18, -0.2, 37.8, MAJ); oneline(GB, 34.74, 0.108, recorder, 0.10, 0.35, 37.8, MAJ, 1); consort(34.74, 36.68, HH[:3], 0.108, 1.15, True)
put(sackbut(['G2', 'D3', 'G3', 'B3'], 1.3, 0.28), 36.684); put(viols(['G2', 'D3', 'B3', 'G4'], 1.4, 0.28, 0.04, 0.5, 2100), 36.684); put(field(0.45), 36.684); strum(['G2', 'D3', 'G3', 'B3', 'D4', 'G4'], 36.684, 0.2, 1.4); put(field(0.22), 34.74); put(sackbut(['G2', 'D3', 'B3'], 0.6, 0.15), 34.74)
music = reverb(music, 1.9, 0.2, seed=5)
MENV = [(0, 1), (38, 1)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
ST = [(-0.3, 6.5, 1), (8.2, 10.7, 1), (18.5, 25.3, 1), (31.2, 38.3, 1)]; bed(air(70, 650), ST, 0.0052, -0.35); bed(air(90, 1000), ST, 0.0048, 0.35)
FIRE = [(6.3, 8.4, .7), (18.5, 19.7, 1), (28.4, 31.4, .5)]; bed(crackle(DUR, 1.0, 20, 33)[:N], FIRE, 0.0070, -0.3)
IN = [(6.3, 8.4, .8), (10.5, 18.7, 1), (25.1, 31.4, 1)]; bed(room(DUR, 34)[:N], IN, 0.0060); bed(air(60, 420), IN, 0.0050, 0.2)
amb = reverb(amb, 1.4, 0.15, seed=9)
# sparrows over the open streets
for j, at in enumerate([0.5, 2.9, 5.6, 9.1, 20.7, 22.2, 24.1, 32.1, 35.2, 36.4]): x = sparrow(0.9, 400 + j) * 0.0035; i = int(at * SR); amb[:, i:i + len(x)] += pan_st(x, -0.6 + 1.2 * hsh(j, 7))[:, :N - i]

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


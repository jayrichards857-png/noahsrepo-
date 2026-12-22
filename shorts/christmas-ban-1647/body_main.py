# ================= THE YEAR CHRISTMAS WAS BANNED: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, written for instruments an English tavern or church of the 1640s would have known: fiddle, recorder, lute, viols,
# tabor, chamber organ, cornett and sackbut, church bells. One jig in D dorian is the thread. It is cut off when the door bursts open,
# comes back for the feast, stops dead at the church organ, turns into a driving fiddle for the riot, is hummed softly in the cellar,
# and returns in D major when the ban ends.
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
# ---- 1. hook: the party (0-1.0), the door (1.02), the storm behind it, four pairs of boots ----
fx.add(shaped(crowd(1.7, 1.0, 11), [(0, 1), (0.95, 1), (1.12, 0.35), (1.7, 0)]), 0.0, 0.020, -0.1); fx.add(clink(1.0, 12), 0.34, 0.016, 0.3); fx.add(clink(0.8, 13), 0.71, 0.012, -0.3)
for j in range(5): fx.add(footstep(1.0, True), 0.05 + 0.238 * j, 0.020, -0.25)
fx.add(boom(1.6, 1.0, 74, 34), 1.02, 0.085); fx.add(crunch_wood(1.0, 14), 1.02, 0.070, 0.15); fx.add(thud(1.0, 15, 90), 1.24, 0.055, 0.25); fx.add(creak(0.4, 0.9, 260, 16), 1.28, 0.010, 0.2)
fx.add(shaped(wind(4.6, 1.0, 17), [(0, 0), (0.08, 1), (0.9, 0.7), (4.1, 0.35), (4.6, 0)]), 1.0, 0.038, 0.2)
for w, (t0, zf, p) in enumerate([(1.0, -4.6, 0.1), (1.42, -5.55, 0.45), (1.78, -6.0, 0.0), (2.15, -7.0, 0.3)]):
    for j, at in enumerate(walk_steps(t0, 2.7, STR(0.95), t0 + 0.55, t0 + (10.6 + zf) / 2.7 + 0.15)):
        fx.add(boot(1.0, 20 + j + 9 * w), at, (0.034 if w == 0 else 0.024) * (1 if at < 3.3 else 0.8), p)
        if w and j % 2 == 0: fx.add(jingle(0.9, 60 + j + 9 * w), at + 0.03, 0.009, p)
# ---- 2. law: the sheet snapped open ----
fx.add(paper(1.0, 0.45), 3.36, 0.026, -0.25); fx.add(rustle(0.35, 0.8, 90), 3.62, 0.010, -0.25); fx.add(jingle(0.9, 30), 4.15, 0.006, 0.4)
# ---- 3. who: a snowy street, steps, a far bell ----
for w, (off, g, p) in enumerate([(0.0, 1.0, -0.6), (0.21, 0.8, 0.5), (0.1, 0.8, -0.3)]):
    for j in range(4): fx.add(snowstep(1.0, 40 + j + 5 * w), 5.45 + off + 0.46 * j, 0.013 * g, p)
fx.add(rustle(0.3, 0.6, 60), 5.85, 0.007, 0.15)
# ---- 4. king: a locked room: keys, wind at the glass ----
fx.add(jingle(1.0, 50), 7.3, 0.011, 0.45); fx.add(jingle(0.8, 51), 7.52, 0.008, 0.45); fx.add(fade(wind(1.6, 1.0, 52, 700), 0.3, 0.4), 7.1, 0.016, -0.4); fx.add(creak(0.45, 0.7, 210, 53), 7.95, 0.008, -0.1)
# ---- 5. commons: a full bench agreeing, a hand on wood, a clerk's pen ----
fx.add(fade(filt(crowd(2.9, 1.0, 60, 0.75), 100, 1800), 0.3, 0.5), 8.45, 0.018, 0.0); fx.add(shaped(murmur(2.9, 1.0, 61, 10), [(0, 0.3), (0.5, 1), (2.3, 1), (2.9, 0)]), 8.45, 0.013, 0.2)
for at in (9.24, 10.2, 10.52): fx.add(thud(0.9, int(at * 10), 150), at, 0.022, -0.3)
fx.add(pen(2.3, 1.0, 62), 8.7, 0.007, 0.05)
# ---- 6-9. feast, drink, food, dance: feet on boards on every beat of the jig ----
fx.add(shaped(crowd(5.6, 1.0, 70), [(0, 0), (0.35, 1), (5.0, 1), (5.6, 0)]), 11.15, 0.017, 0.15); fx.add(shaped(murmur(5.6, 1.0, 71, 12), [(0, 0), (0.3, 1), (5.0, 1), (5.6, 0)]), 11.15, 0.010, -0.2)
for j in range(11):
    at = 11.3 + j * 60 / 126; g = 0.030 if j < 9 else 0.044; fx.add(footstep(1.0, True), at, g, -0.2); fx.add(thud(0.7, 80 + j, 110), at + 0.012, g * 0.5, 0.05); fx.add(footstep(0.9, True), at + 0.317, g * 0.55, 0.2)
for at, p in [(11.9, -0.3), (12.77, 0.35), (13.5, -0.1), (15.62, 0.3)]: fx.add(clink(0.8, int(at * 10)), at, 0.009, p)
fx.add(clink(1.2, 90), 14.5, 0.050, 0.0); fx.add(clink(0.9, 91), 14.515, 0.026, 0.1); fx.add(splash(1.0, 92), 14.54, 0.024, 0.0); fx.add(splash(0.7, 93), 14.74, 0.010, -0.15)
fx.add(thud(0.8, 94, 170), 15.38, 0.016, 0.0)
# ---- 10. church: a stone room, a page turned ----
fx.add(paper(0.7, 0.4), 16.95, 0.012, 0.0); fx.add(thud(0.6, 95, 85), 17.75, 0.012, -0.4)
# ---- 11. ban: three blows on the nail; the sheet and the stamp come from the events ----
for at, g in [(18.42, 0.85), (18.72, 0.92), (19.02, 1.1)]: fx.add(hammer_nail(1.0, int(at * 100)), at, 0.062 * g, 0.05); fx.add(thud(0.9, int(at * 100), 120), at, 0.040 * g, 0.05)
fx.add(fade(wind(2.2, 1.0, 100), 0.3, 0.4), 18.2, 0.013, -0.3)
# ---- 12. shops: bolts, a heavy shutter lifted away and set down; geese ----
fx.add(jingle(1.0, 105), 21.02, 0.012, -0.1); fx.add(creak(0.6, 1.0, 170, 106), 21.15, 0.020, -0.05); fx.add(creak(0.5, 0.8, 230, 107), 21.72, 0.013, 0.0); fx.add(thud(1.0, 108, 85), 22.42, 0.058, 0.1); fx.add(crunch_wood(0.6, 109), 22.43, 0.012, 0.1)
for at, p in [(20.7, 0.4), (20.95, 0.5), (22.95, 0.35), (23.3, 0.5)]: fx.add(honk(0.9, int(at * 10)), at, 0.008, p)
for j in range(6): fx.add(snowstep(1.0, 110 + j), 20.6 + 0.62 * j, 0.012, -0.5 if j % 2 else 0.4)
# ---- 13. riot: a street full of people, running steps, things thrown and broken ----
fx.add(shaped(crowd(2.4, 1.0, 120, 1.05), [(0, 0), (0.4, 0.9), (1.9, 1.0), (2.4, 0)]), 23.75, 0.036, -0.2); fx.add(shaped(crowd(2.4, 1.0, 121, 0.9), [(0, 0), (0.4, 0.9), (1.9, 1.0), (2.4, 0)]), 23.8, 0.032, 0.3)
for j in range(16): fx.add(snowstep(1.0, 130 + j), 24.0 + 0.125 * j + 0.03 * hsh(j, 1), 0.020, -0.6 + 1.2 * hsh(j, 2))
fx.add(glass(0.9, 0.7, 40, 122), 24.95, 0.018, 0.5); fx.add(crunch_wood(0.8, 123), 25.42, 0.020, -0.5)
# ---- 14. map: the candle and the vellum; the pins come from the events ----
fx.add(paper(0.7, 0.3), 25.98, 0.012, 0.0); fx.add(shaped(filt(crowd(1.5, 1.0, 124), 80, 700), [(0, 1), (0.2, 0.5), (1.2, 0.5), (1.5, 1)]), 25.85, 0.016, 0.0)
# ---- 15. riot again: baskets, cabbages and pots in the air, a football, four frightened geese ----
fx.add(shaped(crowd(1.5, 1.0, 140, 1.1), [(0, 0), (0.15, 1), (0.95, 1), (1.5, 0)]), 27.05, 0.042, -0.25); fx.add(shaped(crowd(1.5, 1.0, 141, 0.95), [(0, 0), (0.15, 1), (0.95, 1), (1.5, 0)]), 27.05, 0.038, 0.3)
fx.add(thud(1.0, 142, 140), 27.42, 0.050, 0.0); fx.add(swish(0.8, 0.3, 143), 27.44, 0.016, 0.05)
for j in range(9): fx.add(thud(0.7, 150 + j, 130 + 90 * hsh(j, 3)), 27.15 + 0.1 * j + 0.05 * hsh(j, 4), 0.014, -0.6 + 1.2 * hsh(j, 5))
fx.add(glass(0.7, 0.6, 30, 144), 27.68, 0.016, -0.5)
for at, p in [(27.2, -0.3), (27.45, 0.4), (27.66, 0.1), (27.9, -0.2)]: fx.add(honk(1.0, int(at * 100), 470), at, 0.013, p)
# ---- 16. secret: boots overhead on the snow, a hushed table below ----
for j in range(6): fx.add(filt(snowstep(1.0, 160 + j), 100, 1400), 28.3 + 0.42 * j, 0.020 * (1 - 0.1 * j), -0.5 + 0.2 * j)
fx.add(fade(murmur(2.9, 1.0, 161, 6), 0.8, 0.4), 28.2, 0.008, 0.0); fx.add(clink(0.6, 162), 29.52, 0.009, -0.25); fx.add(clink(0.5, 163), 30.42, 0.006, 0.3)
# ---- 17. years: patrol boots, wind over the roofs ----
for j in range(6): fx.add(snowstep(1.0, 170 + j), 31.2 + 0.43 * j, 0.012, -0.35 if j % 2 else -0.15)
fx.add(fade(wind(2.9, 1.0, 171), 0.4, 0.5), 31.0, 0.020, 0.2); fx.add(honk(0.6, 172), 31.65, 0.005, -0.4)
# ---- 18-19. the king rides in: hooves, cheering, every bell in London ----
for w, (g, p) in enumerate([(1.0, 0.0), (0.7, -0.4), (0.7, 0.35), (0.5, 0.15)]):
    for j in range(13): fx.add(hoof(1.0, 180 + j + 20 * w), 33.85 + w * 0.07 + 0.215 * j + 0.02 * hsh(j + 20 * w, 2), 0.020 * g, p)
fx.add(shaped(crowd(3.2, 1.0, 200, 1.15), [(0, 0), (0.5, 0.8), (1.9, 1.0), (2.7, 0.9), (3.2, 0)]), 33.6, 0.032, -0.3); fx.add(shaped(crowd(3.2, 1.0, 201, 1.05), [(0, 0), (0.5, 0.8), (1.9, 1.0), (2.7, 0.9), (3.2, 0)]), 33.65, 0.030, 0.35)
PEAL = ['D6', 'C#6', 'B5', 'A5', 'G5', 'F#5', 'E5', 'D5']
def peal(t0, t1, step, gain, pan=0.0):
    k = 0
    while t0 + k * step < t1: fx.add(bigben(hz(PEAL[k % 8]) / 2, 1.6, 1.0), t0 + k * step + 0.012 * hsh(k, 9), gain * (0.85 + 0.15 * (k % 8 == 0)), pan + 0.25 * np.sin(k)); k += 1
peal(33.95, 36.4, 0.205, 0.0105, 0.2)
# ---- 20. restored: feet on the snow in time with the dance, a dog, children ----
fx.add(shaped(crowd(2.9, 1.0, 210, 1.12), [(0, 0), (0.4, 1), (2.3, 1), (2.9, 0)]), 36.3, 0.022, 0.2)
for j in range(6): at = 36.45 + j * 60 / 126; fx.add(snowstep(1.2, 211 + j), at, 0.026, -0.1); fx.add(thud(0.5, 220 + j, 95), at + 0.01, 0.012, 0.0); fx.add(snowstep(0.9, 230 + j), at + 0.317, 0.013, 0.15)
for at in (37.32, 37.5): fx.add(bark(1.0, int(at * 10)), at, 0.012, 0.3)
# ---- 21. blame: the street falls quiet and turns round ----
fx.add(shaped(murmur(3.0, 1.0, 240, 9), [(0, 1), (1.4, 0.8), (1.9, 0.15), (3.0, 0.15)]), 39.0, 0.016, 0.0); fx.add(fade(wind(3.2, 1.0, 241), 0.5, 0.5), 38.95, 0.016, -0.2)
for j in range(5): fx.add(snowstep(1.0, 242 + j), 39.05 + 0.27 * j + 0.05 * hsh(j, 1), 0.011, -0.5 + hsh(j, 2))
# ---- 22. truth: the chamber, a page ----
fx.add(fade(murmur(2.7, 1.0, 250, 6), 0.4, 0.4), 42.0, 0.007, 0.1); fx.add(rustle(0.3, 0.6, 60), 42.45, 0.007, 0.1); fx.add(paper(0.6, 0.3), 43.3, 0.008, 0.0)
# ---- 23. end: the same street from above, bells far off ----
fx.add(shaped(crowd(3.4, 1.0, 260, 1.1), [(0, 0), (0.5, 0.9), (1.5, 0.6), (3.4, 0)]), 44.6, 0.017, 0.0); fx.add(fade(wind(3.4, 1.0, 261), 0.8, 0.8), 44.6, 0.009, 0.3); peal(45.0, 47.0, 0.25, 0.0060, -0.1)
# ---- overlay events ----
EV = json.load(open('events.json')); nt = 0
for e in EV:
    k, at = e['kind'], e['t']
    if k == 'tick':
        if e.get('soft'): fx.add(click(0.9, 0.02, 1200, 5000), at, 0.010); nt += 1
        else: fx.add(bigben(293.7, 2.2, 1.0), at, 0.030, 0.0); fx.add(click(1.0, 0.02, 1100, 6000), at, 0.014)
    elif k == 'news': fx.add(paper(1.0, 0.42), at, 0.020)
    elif k == 'stamp': fx.add(seal_press(1.0), at, 0.080); fx.add(thud(1.0, 121, 95), at, 0.055)
    elif k == 'mark': fx.add(swish(0.7, 0.45, 122), at, 0.010)
    elif k == 'print': fx.add(paper(0.9, 0.25), at - 0.1, 0.018, 0.35); fx.add(thud(0.6, int(at * 10), 150), at, 0.018, 0.35)
    elif k == 'pin': fx.add(click(1.0, 0.03, 700, 4200), at, 0.022, -0.2 + 0.1 * (int(at * 10) % 5)); fx.add(thud(0.7, int(at * 100), 210), at, 0.018)
    elif k in ('hdr', 'name', 'title', 'end'): fx.add(whoosh(0.5, 0.5), at - 0.1, 0.0035)
    elif k == 'chip': fx.add(click(0.7, 0.02, 1200, 5000), at + 0.05, 0.0040, -0.2)
fx.y = reverb(fx.y, 1.3, 0.13, seed=7)
FXENV = [(0, 1.000), (5.0, 1.122), (5.4, 2.239), (8.3, 1.995), (8.5, 1.259), (11.0, 1.122), (11.3, 1.000), (16.5, 1.000), (16.8, 1.995), (18.2, 1.778), (18.4, 1.000), (19.4, 1.000), (20.0, 2.239), (21.0, 1.995), (22.2, 1.585), (22.45, 1.000), (22.8, 1.778), (23.7, 1.585), (24.0, 1.000), (28.0, 1.000), (28.4, 2.818), (30.8, 2.512), (31.2, 1.778), (32.6, 1.413), (33.0, 1.000), (36.3, 1.000), (37.5, 1.259), (39.0, 1.259), (41.0, 1.585), (42.0, 2.818), (44.4, 2.512), (45.0, 1.122), (48, 1.122)]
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
E8 = 60 / 126 / 3   # one quaver of the jig: 126 beats a minute, three quavers to a beat, the same pulse the dancers move to
# the jig, in quavers: (note, length)
JA = [('D5', 2), ('E5', 1), ('F5', 1), ('E5', 1), ('D5', 1), ('C5', 2), ('A4', 1), ('C5', 1), ('D5', 1), ('E5', 1), ('F5', 2), ('G5', 1), ('A5', 1), ('G5', 1), ('F5', 1), ('E5', 2), ('C5', 1), ('D5', 3)]
JB = [('A5', 2), ('F5', 1), ('G5', 1), ('F5', 1), ('E5', 1), ('F5', 2), ('D5', 1), ('E5', 1), ('D5', 1), ('C5', 1), ('D5', 1), ('E5', 1), ('F5', 1), ('G5', 1), ('F5', 1), ('E5', 1), ('D5', 3), ('D5', 3)]
HA = [['D3', 'A3', 'D4'], ['C3', 'G3', 'E4'], ['F3', 'A3', 'C4'], ['A2', 'E3', 'C4']]; HB = [['D3', 'A3', 'F4'], ['Bb2', 'F3', 'D4'], ['G2', 'D3', 'Bb3'], ['D3', 'A3', 'D4']]
MAJ = lambda n: n.replace('F', 'F#').replace('C', 'C#').replace('Bb', 'B')
def tune(seq, t0, e8, fn, vel, pan=0.0, t1=99, maj=False, octave=0):
    at = t0
    for nm, k in seq:
        if at >= t1 - 0.02: break
        d = min(k * e8, t1 - at); put(fn(hz(MAJ(nm) if maj else nm) * 2 ** octave, d * 0.93, vel * (1.12 if k > 1 else 0.92)), at, 1.0, pan); at += k * e8
def jigband(t0, t1, chords, e8=E8, vel=1.0, maj=False, drone=None):   # lute strums and tabor under the tune: ONE-two-three FOUR-five-six
    b = 0
    while t0 + b * 6 * e8 < t1 - 0.05:
        ch = [MAJ(c) if maj else c for c in chords[b % len(chords)]]; T0 = t0 + b * 6 * e8
        for q, (g, hi) in enumerate([(1.0, False), (0, 0), (0.35, True), (0.75, False), (0.3, True), (0.45, True)]):
            at = T0 + q * e8
            if g and at < t1 - 0.03: put(tabor(0.20 * g * vel, hi, q), at, 1.0, 0.2)
        for q, g in [(0, 1.0), (2, 0.6), (3, 0.85), (5, 0.6)]:
            at = T0 + q * e8
            if at < t1 - 0.03:
                for j, nm in enumerate(ch): put(lute(hz(nm), 0.5, 0.11 * g * vel), at + 0.006 * j, 1.0, -0.3)
        if T0 < t1 - 0.05: put(viols([ch[0]], min(6 * e8 * 0.96, t1 - T0), 0.16 * vel, 0.03, 0.12, 1100), T0, 1.0, -0.1)
        b += 1

# ---- hook: we walk in on the last bars of the jig; the bow is dragged off the string when the door goes ----
tune([('G5', 1), ('F5', 1), ('E5', 1), ('F5', 1), ('G5', 1), ('E5', 1)], 0.03, E8, fiddle, 0.24, -0.15, 1.0); tune([('G5', 1), ('F5', 1), ('E5', 1), ('F5', 1), ('G5', 1), ('E5', 1)], 0.03, E8, recorder, 0.12, 0.25, 1.0); jigband(0.03, 1.0, [['G2', 'D3', 'Bb3']], vel=1.0)
n = int(0.32 * SR); t_ = tt(n); put(0.13 * norm(filt(2 * ((np.cumsum(620 * np.exp(-t_ * 5.5)) / SR) % 1) - 1 + 0.5 * nz(n), 200, 3500)) * np.exp(-t_ * 9), 0.985, 1.0, -0.15)
put(viols(['D2', 'A2'], 4.5, 0.30, 0.02, 0.8, 900), 1.02); put(tremolo(['D3', 'F3'], 4.3, 0.16, 9, 1400, 0.25, 0.6), 1.1, 1.0, 0.2); put(tremolo(['Eb3', 'A3'], 1.3, 0.10, 10, 1600, 0.6, 0.4), 3.2, 1.0, -0.2)
for at, g in [(1.02, 1.0), (1.72, 0.42), (2.42, 0.46), (3.12, 0.5), (3.82, 0.55)]: put(field(0.34 * g), at)
put(sackbut(['D2', 'A2', 'Eb3'], 0.95, 0.30), 4.46); put(field(0.5), 4.46); put(viols(['D2', 'A2', 'D3'], 1.0, 0.22, 0.03, 0.6, 1200), 4.46)
# ---- who / king: a question on the lute, answered by a lone cornett over viols: a king with no power ----
for j, (nm, at) in enumerate([('D3', 5.4), ('A3', 5.63), ('D4', 5.86), ('F4', 6.09), ('E4', 6.32), ('C4', 6.55), ('A3', 6.78), ('E4', 7.01)]): put(lute(hz(nm), 1.5, 0.24), at, 1.0, -0.2 + 0.05 * j)
put(viols(['D2', 'A2', 'F3'], 1.95, 0.15, 0.3, 0.4, 1100), 5.38); put(viols(['Bb1', 'F2', 'D3', 'F3'], 1.45, 0.20, 0.2, 0.4, 1200), 7.15); line([('F4', 7.25, 0.62), ('E4', 7.87, 0.28), ('D4', 8.15, 0.45)], lambda nm, at, d: put(cornett(hz(nm), d, 0.14), at, 1.0, 0.2))
# ---- commons: a stiff pavan: organ, viols, a slow drum ----
for at, ch in [(8.55, ['D2', 'A2', 'F3', 'A3']), (9.24, ['C2', 'G2', 'E3', 'G3']), (9.93, ['Bb1', 'F2', 'D3', 'F3']), (10.62, ['A1', 'E2', 'C#3', 'A3'])]: put(viols(ch, 0.72, 0.24, 0.05, 0.2, 1500), at, 1.0, 0.1); put(organ(ch[1:], 0.66, 0.10), at, 1.0, -0.1); put(field(0.24), at); put(field(0.12), at + 0.46)
line([('A4', 8.55, 0.62), ('G4', 9.24, 0.62), ('F4', 9.93, 0.4), ('E4', 10.35, 0.24), ('E4', 10.62, 0.6)], lambda nm, at, d: put(cornett(hz(nm), d, 0.10), at, 1.0, 0.25))
# ---- feast: the jig in full; drums and strings drop out one by one as the word "religion" comes near ----
tune(JA + JB, 11.3, E8, fiddle, 0.24, -0.15, 16.58); tune(JA, 13.2, E8, recorder, 0.0, 0.25, 13.3); tune([('F5', 2), ('G5', 1), ('A5', 1), ('G5', 1), ('F5', 1), ('E5', 2), ('C5', 1), ('D5', 3)] + JB, 13.205, E8, recorder, 0.13, 0.3, 16.58)
jigband(11.3, 16.6, HA + HB, vel=1.0)
# ---- church: only the organ ----
put(organ(['D3', 'A3', 'D4', 'F4'], 0.86, 0.26, 0.3), 16.64, 1.0, 0.0); put(organ(['C3', 'G3', 'C4', 'E4'], 0.42, 0.26, 0.3), 17.36, 1.0, 0.0); put(organ(['A2', 'E3', 'A3', 'C#4'], 0.62, 0.27, 0.45), 17.78, 1.0, 0.0); put(bigben(146.8, 2.6), 16.66, 0.10, 0.3)
# ---- ban: the drum of a proclamation; everything lands on the third blow ----
put(viols(['D2', 'A2'], 2.2, 0.26, 0.05, 0.5, 1000), 18.35); put(tremolo(['D3', 'F3', 'A3'], 0.8, 0.13, 10, 1700, 0.3, 0.05), 18.3, 1.0, 0.2)
for j in range(6): put(field(0.10 + 0.035 * j), 18.42 + 0.1 * j)
put(sackbut(['D2', 'A2', 'D3', 'F3'], 0.8, 0.32), 19.04); put(field(0.55), 19.04); put(viols(['Bb1', 'F2', 'D3'], 0.75, 0.24, 0.05, 0.3, 1300), 19.72); put(field(0.3), 19.72)
# ---- shops: a lament: the bass walks down, a viol leans on each note ----
for j, (b, ch) in enumerate([('D2', ['A2', 'F3']), ('C2', ['G2', 'E3']), ('Bb1', ['F2', 'D3']), ('A1', ['E2', 'C#3'])]): at = 20.4 + j * 0.9; put(viols([b] + ch, 1.0, 0.25, 0.08, 0.3, 1200), at, 1.0, 0.05); put(field(0.20), at); put(field(0.10), at + 0.6)
line([('F4', 20.45, 0.8), ('E4', 21.3, 0.45), ('G4', 21.75, 0.4), ('F4', 22.2, 0.8), ('E4', 23.1, 0.45), ('C#4', 23.55, 0.4)], lambda nm, at, d: put(viols([nm], d + 0.1, 0.20, 0.09, 0.2, 2300), at, 1.0, -0.25))
# ---- riot: the jig again, faster, lower, driven by the drum; it holds its breath over the map ----
R8 = 0.128
tune([('D4', 1), ('E4', 1), ('F4', 1), ('G4', 1), ('F4', 1), ('E4', 1), ('F4', 1), ('G4', 1), ('A4', 1), ('C5', 1), ('A4', 1), ('G4', 1), ('A4', 1), ('C5', 1), ('D5', 1)], 24.02, R8, fiddle, 0.27, -0.2, 25.95)
j = 0
while 24.02 + j * R8 < 25.9: put(field(0.36 if j % 6 == 0 else 0.26 if j % 3 == 0 else 0.10), 24.02 + j * R8); put(viols([['D2', 'D3'], ['Bb1', 'Bb2'], ['C2', 'C3']][min(2, j // 6)], R8 * 1.1, 0.24 if j % 3 == 0 else 0.15, 0.01, 0.05, 1600), 24.02 + j * R8, 1.0, 0.1); j += 1
put(viols(['D2', 'A2'], 1.3, 0.20, 0.05, 0.3, 900), 25.94); put(tremolo(['D4', 'F4', 'A4'], 1.2, 0.09, 11, 2400, 0.7, 0.05), 25.96, 1.0, 0.2)
for k in range(8): put(field(0.07 + 0.02 * k), 26.35 + 0.0964 * k)
tune([('A4', 1), ('C5', 1), ('D5', 1), ('F5', 1), ('E5', 1), ('D5', 1), ('D5', 2)], 27.13, R8, fiddle, 0.28, -0.2, 28.1); j = 0
while 27.13 + j * R8 < 28.05: put(field(0.38 if j % 6 == 0 else 0.26 if j % 3 == 0 else 0.11), 27.13 + j * R8); put(viols(['D2', 'D3'], R8 * 1.1, 0.24 if j % 3 == 0 else 0.15, 0.01, 0.05, 1700), 27.13 + j * R8, 1.0, 0.1); j += 1
put(viols(['D2', 'A2', 'D3'], 0.8, 0.2, 0.03, 0.6, 1100), 28.1)
# ---- secret: the same tune at half speed, whispered: lute and one recorder ----
S8 = 0.235
tune([('D4', 2), ('E4', 1), ('F4', 1), ('E4', 1), ('D4', 1), ('C4', 2), ('A3', 1), ('D4', 3)], 28.28, S8, recorder, 0.17, 0.2, 31.1, octave=1)
for at, ch in [(28.28, ['D3', 'A3', 'F4']), (29.69, ['F3', 'C4', 'A4']), (30.395, ['Bb2', 'F3', 'D4'])]:
    for j in range(6):
        if at + j * S8 < 31.0 and (at < 29 or j < 3): put(lute(hz(ch[[0, 1, 2, 1, 2, 1][j]]), 1.6, 0.22), at + j * S8, 1.0, -0.25)
put(viols(['D2', 'A2'], 1.5, 0.11, 0.4, 0.4, 900), 28.25); put(viols(['F2', 'C3'], 0.8, 0.11, 0.2, 0.3, 900), 29.68); put(viols(['Bb1', 'F2'], 0.9, 0.12, 0.2, 0.3, 900), 30.38)
# ---- years: a held fifth, the lute counting; it rises a step at a time towards the king ----
put(viols(['D2', 'A2'], 2.7, 0.20, 0.5, 0.4, 900), 31.05); put(viols(['F3', 'A3'], 1.4, 0.11, 0.5, 0.3, 1300), 31.1, 1.0, 0.2); put(viols(['G3', 'C#4'], 1.35, 0.15, 0.4, 0.2, 1700), 32.45, 1.0, 0.2); put(viols(['A1', 'A2', 'E3'], 1.0, 0.20, 0.3, 0.15, 1300), 32.8)
for j, nm in enumerate(['D4', 'A3', 'D4', 'E4', 'F4', 'A3', 'F4', 'G4', 'A4', 'E4', 'A4', 'C#5']): put(lute(hz(nm), 0.9, 0.17 + 0.006 * j), 31.1 + 0.221 * j, 1.0, -0.2)
put(riser(0.9, 0.10), 32.9); put(troll(hz('A2'), 0.75, 0.03, 0.20, 16), 33.0)
# ---- procession: D major at last: cornetts and sackbuts over the marching drum ----
P4 = 0.45
for at, ch in [(33.76, ['D2', 'A2', 'D3', 'F#3', 'A3']), (34.66, ['G2', 'D3', 'G3', 'B3']), (35.11, ['A2', 'E3', 'A3', 'C#4']), (35.56, ['D2', 'A2', 'D3', 'F#3', 'A3'])]: put(sackbut(ch, 0.86 if ch[0] == 'D2' else 0.43, 0.27), at, 1.0, 0.15); put(viols(ch, 0.9, 0.20, 0.03, 0.2, 2000), at, 1.0, -0.15)
line([('A4', 33.76, .22), ('A4', 33.985, .22), ('D5', 34.21, .42), ('F#5', 34.66, .3), ('E5', 34.97, .13), ('D5', 35.11, .22), ('E5', 35.335, .22), ('F#5', 35.56, .85)], lambda nm, at, d: put(cornett(hz(nm), d, 0.19), at, 1.0, 0.2)); line([('F#4', 33.76, .22), ('F#4', 33.985, .22), ('A4', 34.21, .42), ('D5', 34.66, .42), ('A4', 35.11, .42), ('A4', 35.56, .85)], lambda nm, at, d: put(cornett(hz(nm), d, 0.11), at, 1.0, -0.2))
for j in range(12): put(field([0.34, 0.10, 0.20, 0.12][j % 4]), 33.76 + 0.225 * j)
# ---- restored: the jig comes home in the major, everyone playing ----
tune(JA, 36.45, E8, fiddle, 0.25, -0.15, 38.98, maj=True); tune(JA, 36.45, E8, recorder, 0.14, 0.3, 38.98, maj=True); tune(JA, 36.45, E8, cornett, 0.09, 0.1, 38.98, maj=True, octave=-1); jigband(36.45, 38.98, [['D3', 'A3', 'F4'], ['A2', 'E3', 'C4'], ['D3', 'A3', 'D4']], vel=1.1, maj=True)
# ---- blame: the music looks over its shoulder: a curtal and plucked viols, then one dark chord on his name ----
put(viols(['D2', 'A2', 'F3'], 2.0, 0.19, 0.15, 0.4, 1000), 38.98)
line([('D3', 39.1, .2), ('F3', 39.45, .2), ('A3', 39.8, .2), ('G#3', 40.15, .35), ('A3', 40.55, .2)], lambda nm, at, d: put(bassoon(hz(nm), d, 0.17), at, 1.0, 0.1))
for j, at in enumerate([39.1, 39.45, 39.8, 40.15, 40.5]): put(pizz(hz(['D2', 'D3', 'F2', 'E2', 'A2'][j]), 0.24), at, 1.0, -0.2)
put(sackbut(['D2', 'A2', 'D3', 'F3'], 1.0, 0.27), 40.9); put(viols(['Bb1', 'F2', 'D3', 'F3'], 1.25, 0.24, 0.05, 0.5, 1200), 40.9); put(field(0.45), 40.9)
# ---- truth: the question from the start, now with an answer: G, A, and home ----
for j, (nm, at) in enumerate([('G3', 42.12), ('D4', 42.38), ('B4', 42.64), ('G4', 42.9), ('A3', 43.2), ('E4', 43.46), ('C#5', 43.72), ('A4', 43.98), ('C#5', 44.24), ('E5', 44.5)]): put(lute(hz(nm), 1.5, 0.23), at, 1.0, -0.2 + 0.04 * j)
put(viols(['G2', 'D3', 'B3'], 1.1, 0.19, 0.3, 0.3, 1400), 42.08); put(viols(['A2', 'E3', 'C#4'], 1.6, 0.20, 0.25, 0.25, 1600), 43.15); put(organ(['A3', 'E4'], 1.0, 0.07, 0.3), 43.7)
# ---- end: the first phrase once more, broad and warm, and a bell to close ----
W8 = 0.19
for at, d, ch in [(44.76, 1.14, ['D2', 'A2', 'D3', 'F#3', 'A3']), (45.9, 0.57, ['G2', 'D3', 'G3', 'B3']), (46.47, 1.5, ['D2', 'A2', 'D3', 'A3', 'D4', 'F#4'])]: put(viols(ch, d + 0.3 if d > 1.2 else d + 0.1, 0.28, 0.06, 0.7 if d > 1.2 else 0.2, 2100), at, 1.0, -0.1); put(sackbut(ch[:4], d, 0.13), at, 1.0, 0.2); put(organ(ch[1:4], d, 0.09, 0.6), at)
tune([('D5', 2), ('E5', 1), ('F#5', 1), ('E5', 1), ('D5', 1), ('B4', 1), ('D5', 1), ('E5', 1), ('D5', 7)], 44.76, W8, fiddle, 0.22, -0.2, 47.9); tune([('D5', 2), ('E5', 1), ('F#5', 1), ('E5', 1), ('D5', 1), ('B4', 1), ('D5', 1), ('E5', 1), ('F#5', 7)], 44.76, W8, recorder, 0.15, 0.25, 47.9)
for j, nm in enumerate(['D3', 'A3', 'F#4', 'D3', 'A3', 'F#4', 'G3', 'D4', 'B4', 'D3', 'A3', 'D4', 'F#4', 'A4', 'D5']): put(lute(hz(nm), 1.8, 0.19), 44.76 + W8 * j, 1.0, -0.3)
put(field(0.30), 44.76); put(field(0.20), 45.9); put(field(0.34), 46.47); put(bigben(293.7, 3.0), 46.47, 0.14, 0.2)
music = reverb(music, 1.9, 0.22, seed=5)
MENV = [(0, 1.122), (0.95, 1.122), (1.5, 1.585), (3.2, 1.496), (4.3, 1.122), (5.0, 1.000), (5.4, 1.122), (7.1, 1.259), (7.5, 1.585), (10.6, 1.585), (11.2, 1.000), (18.0, 1.000), (18.4, 1.122), (19.3, 1.122), (19.8, 1.585), (23.6, 1.413), (24.0, 0.891), (25.8, 0.841), (26.0, 1.585), (26.9, 1.413), (27.15, 0.891), (28.0, 0.891), (28.4, 0.944), (30.0, 0.891), (31.0, 0.794), (31.4, 1.259), (32.8, 1.259), (33.6, 1.000), (36.4, 1.000), (39.2, 1.122), (40.6, 1.122), (41.2, 1.334), (41.7, 1.995), (42.1, 1.413), (44.0, 1.413), (44.7, 1.000), (48, 1.000)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)

def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
ST = [(5.3, 7.2, 1), (18.3, 25.95, 1), (27.12, 28.3, 1), (31.05, 42.1, 1), (44.7, 48.3, .9)]; bed(air(70, 650), ST, 0.0052, -0.35); bed(air(90, 1000), ST, 0.0048, 0.35)
FIRE = [(-0.3, 5.4, 1), (11.2, 16.65, 1), (28.4, 31.1, .8)]; bed(crackle(DUR, 1.0, 20, 33)[:N], FIRE, 0.0090, -0.3)
IN = [(7.1, 8.6, 1), (8.4, 11.4, 1), (16.55, 18.4, 1), (25.9, 27.2, .8), (28.3, 31.1, .8), (42.0, 44.8, 1)]; bed(room(DUR, 34)[:N], IN, 0.0060); bed(air(60, 420), IN, 0.0050, 0.2)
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
fx.y *= 2.5; amb *= 4.2
mix = np.stack([voice, voice]) * 0.95 + music * music_g * (1 - 0.38 * duckv) + fx.y * (1 - 0.42 * duckv) + amb * (1 - 0.25 * duckv)
fo = int(1.0 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')


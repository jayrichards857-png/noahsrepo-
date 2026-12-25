# writes body_main.py for this Short: shared synth helpers (parts.py) + this story's own effects, music and room tones
P1, P2, P3 = eval(open('nm/parts.py').read())
HEAD = '''# ================= THE BIRDS THAT HID THE SUN: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original. Piano, a country fiddle, horns and strings share one five-note rising figure, the flight. It gathers while the sun
# goes out, plays as a street tune in Columbus, darkens, opens to its widest over the billions, is broken up by the drums of the hunt, loses
# its notes one at a time as the flocks go, is left to a lone piano at the zoo, and comes back once, slower, over an empty sky.
'''
SFX = '''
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
'''
MUS = '''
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
'''
P2 = P2.replace('48.4', '55.0'); P3 = P3.replace('48.4', '55.0').replace('v_db - 13 - m_db', 'v_db - 11.8 - m_db')
i = P3.index('IN = [('); j = P3.index('amb = reverb')
P3 = P3[:i] + """OUT = [(-0.3, 2.8, .8), (4.8, 7.6, 1), (10.2, 13.5, 1), (19.4, 23.5, .8), (27.8, 38.0, 1), (40.4, 48.4, 1), (48.1, 55.0, .9)]; bed(air(70, 650), OUT, 0.0060, -0.35); bed(air(90, 1400), OUT, 0.0045, 0.35)   # open air
DARK = [(2.6, 5.1, 1), (13.3, 19.6, 1), (23.4, 28.2, .8)]; bed(air(45, 260), DARK, 0.0085, 0.1); bed(air(200, 700), DARK, 0.0025, -0.2)
MAPB = [(7.4, 10.5, 1), (37.8, 40.6, 1)]; bed(air(60, 300), MAPB, 0.0050, 0.0)
""" + P3[j:]
open('body_main.py', 'w').write(HEAD + P1 + SFX + P2 + MUS + P3)

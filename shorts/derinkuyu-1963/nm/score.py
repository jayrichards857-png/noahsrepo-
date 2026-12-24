# writes body_main.py for this Short: shared synth helpers (parts.py) + this story's own effects, music and room tones
P1, P2, P3 = eval(open('nm/parts.py').read())
HEAD = '''# ================= THE CITY UNDER THE BASEMENT: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original. A long-necked lute, a breathy end-blown flute, a goatskin frame drum, low strings and voices. It starts on one held
# note in a cellar, opens as the lamps come on, walks through the village, goes hollow in the passage, steps down a level at a time, holds
# a sung chord for the church, turns to drums for the rolling door, widens for the people who lived there, and settles in the last frame.
'''
SFX = '''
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
fx.add(fade(murmur(2.9, 1.0, 9, 9), 0.25, 0.35), 5.2, 0.030, -0.2); fx.add(hen(1.0, 2), 5.42, 0.030, 0.45); fx.add(hen(1.0, 5), 7.36, 0.018, 0.4); fx.add(lark(1.0, 1.2, 4), 6.2, 0.010, -0.5); fx.add(fade(wind(2.9, 1.0, 12, 500), 0.4, 0.4), 5.2, 0.012); steps(5.5, 6, 0.46, 0.022, -0.3, footstep_d := (lambda v, s: footstep(v)), 3)
# 4. renovating: three blows of the pick
for h in (8.42, 8.92, 9.38): fx.add(swish(1.0, 0.18, int(h * 9)), h - 0.17, 0.028); fx.add(pickhit(1.0, int(h * 10)), h, 0.13, -0.1); fx.add(crumbs(0.35, 1.0, int(h * 7)), h + 0.02, 0.04, -0.2)
[fx.add(block(1.0, 50 + j), a, 0.085, -0.2 + 0.2 * j) for j, a in enumerate((9.56, 9.72, 9.98))]
# 5. through the gap
[fx.add(block(1.0, 60 + j), 11.14 + 0.13 * j, 0.09, -0.25 + 0.2 * j) for j in range(4)]; fx.add(crumbs(0.8, 1.0, 14), 11.16, 0.045); fx.add(fade(wind(2.2, 1.0, 21, 260), 0.5, 0.6), 10.2, 0.035); fx.add(drip(1.0, 820), 10.72, 0.022, 0.5); fx.add(drip(1.0, 980), 12.1, 0.018, -0.5)
fx.add(creak(0.22, 1.0, 420, 4), 10.4, 0.012, 0.2)
# 6. narrator in the cellar
steps(12.5, 2, 0.42, 0.04, 0.2, lambda v, s: footstep(v), 7); fx.add(drip(1.0, 900), 13.7, 0.012, -0.6)
# 7. map
fx.add(fade(paper(0.9, 0.35), 0.02, 0.1), 14.76, 0.05); fx.add(swish(1.0, 0.2, 6), 15.27, 0.03); fx.add(tap(1.0), 15.46, 0.12); fx.add(ding_ := bell(hz('A5'), 1.1, 1.0), 15.48, 0.016)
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
'''.replace("footstep_d := (lambda v, s: footstep(v))", "lambda v, s: footstep(v)").replace("ding_ := ", "")
MUS = '''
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
'''
P2 = P2.replace('48.4', '47.6'); P3 = P3.replace('48.4', '47.6')
i = P3.index('IN = [('); j = P3.index('amb = reverb')
P3 = P3[:i] + """IN = [(-0.3, 2.8, 1), (8.0, 14.8, 1), (20.6, 33.9, 1), (41.3, 43.3, .7)]; bed(air(45, 260), IN, 0.0075, 0.1); bed(air(150, 420), IN, 0.0030, -0.2)   # still air in a rock room
DEEP = [(2.6, 5.3, 1), (16.3, 20.8, 1), (33.8, 38.0, 1), (43.1, 48.0, .8)]; bed(air(50, 300), DEEP, 0.0070, -0.1); bed(air(260, 700), DEEP, 0.0020, 0.3)
OUT = [(5.15, 8.1, 1), (37.85, 41.5, 1)]; bed(air(70, 650), OUT, 0.0060, -0.35); bed(air(90, 1400), OUT, 0.0050, 0.35)
""" + P3[j:]
open('body_main.py', 'w').write(HEAD + P1 + SFX + P2 + MUS + P3)

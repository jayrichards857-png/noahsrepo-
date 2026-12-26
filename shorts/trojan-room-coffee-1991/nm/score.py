# writes body_main.py for this Short: shared synth helpers (parts.py) + this story's own effects, music and room tones
P1, P2, P3 = eval(open('nm/parts.py').read())
HEAD = '''# ================= THE FIRST WEBCAM: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original. Five plucked notes ask one question all the way through: is there any coffee? It creeps along on pizzicato, climbs the
# stairs, runs out of breath over the empty pot, and gets its answer (the same notes turned to rise) when the idea arrives. The answer picks up
# a soft computer pulse along the wire, grows into strings and horns for the name, circles the globe, and is left to a piano at the switch-off.
'''
SFX = '''
def plip(vel=1.0, f=900): n = int(0.22 * SR); t = tt(n); fr = f * (1 + 1.1 * np.minimum(1, t / 0.05)); return vel * norm(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 34) + 0.25 * filt(nz(n), 2000, 8000) * np.exp(-t * 200))
def glassy(vel=1.0, f=2100, d=0.6): n = int(d * SR); t = tt(n); return vel * norm(sum(g * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, g, k in ((1, 1, 9), (1.52, .6, 12), (2.73, .4, 18), (4.1, .2, 26))) + 0.2 * filt(nz(n), 3000, 11000) * np.exp(-t * 120))
def mugt(vel=1.0, f=1250): n = int(0.2 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 32) + 0.6 * np.sin(2 * np.pi * f * 2.31 * t) * np.exp(-t * 46) + 0.5 * filt(nz(n), 700, 5000) * np.exp(-t * 110))
def keys(d, vel=1.0, seed=3, rate=9.0):   # typing on heavy keyboards
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n); a = 0.02
    while a < d - 0.1: m = int(0.05 * SR); i = int(a * SR); u = tt(m); x[i:i + m] += r.uniform(.4, 1) * (filt(r.standard_normal(m), 900, 6000) * np.exp(-u * 150) + 0.5 * np.sin(2 * np.pi * r.uniform(210, 330) * u) * np.exp(-u * 90)); a += r.exponential(1 / rate) * 0.6 + 0.045 + (0.25 if r.random() < 0.06 else 0)
    return vel * norm(x)
def chalkd(d, vel=1.0, seed=2): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 1800, 7500) * (0.55 + 0.45 * np.sin(2 * np.pi * r.uniform(17, 30) * t)) + 0.25 * filt(r.standard_normal(n), 500, 1200)) * np.minimum(1, t / 0.012) * np.minimum(1, (d - t) / 0.03)
def ratchet(k=6, dt=0.055, vel=1.0): n = int((k * dt + 0.1) * SR); x = np.zeros(n); [x.__setitem__(slice(int(j * dt * SR), int(j * dt * SR) + int(0.03 * SR)), x[int(j * dt * SR):int(j * dt * SR) + int(0.03 * SR)] + filt(nz(int(0.03 * SR)), 1500, 7000) * np.exp(-tt(int(0.03 * SR)) * 260)) for j in range(k)]; return vel * norm(x)
def zap(d, vel=1.0, f0=300, f1=1900, seed=4): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); u = t / d; fr = f0 * (f1 / f0) ** u; s = 2 * ((np.cumsum(fr) / SR) % 1) - 1; return vel * norm(filt(s, 200, 5000) * (0.6 + 0.4 * np.sin(2 * np.pi * 50 * t)) + 0.5 * filt(r.standard_normal(n), 1500, 7000)) * np.sin(np.pi * u) ** 0.5
def crton(vel=1.0): n = int(0.9 * SR); t = tt(n); return vel * norm(1.2 * np.sin(2 * np.pi * 62 * t) * np.exp(-t * 18) + 0.5 * filt(nz(n), 300, 5000) * np.exp(-t * 60) + 0.16 * np.sin(2 * np.pi * np.cumsum(5200 * (1 - np.exp(-t * 9)) + 900) / SR) * np.exp(-t * 3.2))
def crtoff(vel=1.0): n = int(0.8 * SR); t = tt(n); return vel * norm(0.55 * np.sin(2 * np.pi * np.cumsum(5200 * np.exp(-t * 7) + 60) / SR) * np.exp(-t * 6) + 1.0 * np.sin(2 * np.pi * 54 * t) * np.exp(-t * 14) + 0.5 * filt(nz(n), 400, 6000) * np.exp(-t * 45) + 0.15 * filt(nz(n), 3000, 9000) * np.exp(-t * 7))
def scan(vel=1.0): n = int(0.17 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(1500 - 5200 * t) / SR) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 95 * t))) + 0.4 * filt(nz(n), 1500, 6000)) * seg(n, 0.004, 0.03)
def dialtones(d, vel=1.0, seed=7):   # a computer talking down a line: invented tones, then hash
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); x = np.zeros(n); a = 0.0
    while a < d * 0.55: m = int(r.uniform(0.045, 0.085) * SR); i = int(a * SR); u = tt(m); f = r.choice([620, 840, 1130, 1420, 1770]); x[i:i + m] += (np.sin(2 * np.pi * f * u) + 0.6 * np.sin(2 * np.pi * f * 1.37 * u)) * seg(m, 0.004, 0.008); a += m / SR + 0.012
    i = int(d * 0.58 * SR); u = tt(n - i); x[i:] += 0.8 * filt(r.standard_normal(n - i), 900, 3300) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 37 * u))) * np.minimum(1, u / 0.02) * np.exp(-u * 2.2); return vel * norm(filt(x, 400, 3600))
def pour(d, vel=1.0, seed=5):   # coffee running into a filling glass jug
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); x = 0.5 * filt(r.standard_normal(n), 500, 4200) * (0.8 + 0.2 * np.sin(2 * np.pi * 7 * t))
    for _ in range(int(34 * d)): a = r.random() * (d - 0.06); m = int(0.05 * SR); i = int(a * SR); u = tt(m); f = r.uniform(480, 900) * (1 + 0.8 * a / d); x[i:i + m] += r.uniform(.3, 1.1) * np.sin(2 * np.pi * np.cumsum(f * (1 + 6 * u)) / SR) * np.exp(-u * 70)
    return vel * norm(x)
def gurgle(d, vel=1.0, seed=8): r = np.random.default_rng(seed); n = int(d * SR); x = filt(r.standard_normal(n), 180, 900) * np.clip(filt(r.standard_normal(n), 2, 9) * 14, 0, 2); return vel * norm(x)
def sea(d, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm(filt(nz(n), 180, 2600) * (0.35 + 0.65 * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2))
# 1. the empty pot
fx.add(glassy(1.0, 1900), 0.03, 0.030, 0.1); fx.add(fade(swish(1.0, 0.55, 4), 0.05, 0.2), 0.08, 0.030, 0.1)
for a in (1.17, 1.32, 1.47): fx.add(glassy(1.0, 2300 + 400 * (a - 1), 0.2), a, 0.011, 0.1)
for a in (2.03, 2.17): fx.add(glassy(1.0, 2500, 0.2), a, 0.011, 0.1)
fx.add(plip(1.0, 760), 1.69, 0.085, -0.1); fx.add(plip(1.0, 880), 2.42, 0.080, -0.1)
# 2. Cambridge
steps(2.65, 4, 0.36, 0.022, -0.5, lambda v, s: footstep(v), 3); fx.add(fade(rattle(1.2, 1.0, 5), 0.2, 0.3), 2.65, 0.010, 0.25); fx.add(jingle(1.0, 5), 3.08, 0.030, 0.3); fx.add(jingle(0.9, 6), 3.22, 0.026, 0.3); fx.add(fade(rustle(1.3, 1.0, 60, 1500, 7000, 9), 0.2, 0.3), 2.6, 0.014); fx.add(fade(murmur(1.3, 1.0, 4, 5), 0.2, 0.3), 2.6, 0.018)
# 3. nobody has any coffee
fx.add(fade(keys(1.5, 1.0, 5, 3.5), 0.05, 0.1), 3.95, 0.022, -0.3); fx.add(mugt(1.0, 1150), 4.28, 0.030, 0.4); fx.add(creak(0.4, 1.0, 260, 5), 4.55, 0.018, -0.5); fx.add(swish(1.0, 0.4, 6), 4.0, 0.022, 0.3)
# 4. pulling back through the building; the mug hops up the stairs
fx.add(whoosh(1.1, 1.0), 5.42, 0.050)
for j in range(17): a = 5.72 + 1.50 * (0.65 * j / 16 + 0.35 * (3 * (j / 16) ** 2 - 2 * (j / 16) ** 3)); fx.add(tap(1.0), a, 0.040 * (0.75 + 0.25 * (j % 2)), -0.35 + 0.045 * j); fx.add(plip(1.0, 420 * 2 ** (j / 14)), a, 0.012, -0.35 + 0.045 * j)
fx.add(glassy(1.0, 1568, 0.9), 7.30, 0.030, 0.35)
# 5. the stairs
for w, (q0, q1, g, p) in enumerate([(0.5, 7.9, 0.055, 0.0), (1.4, 7.6, 0.026, 0.15), (1.6, 8.0, 0.026, -0.2), (1.0, 7.4, 0.020, 0.3)]):
    for k in range(int(q0 + 0.5), int(q1 + 1)):
        a = 7.62 + 1.42 * (k - 0.2 - q0) / (q1 - q0)
        if 7.63 < a < 9.0: fx.add(boot(0.9 + 0.1 * (k % 2), 10 * w + k), a, g, p + 0.1 * (-1) ** k)
fx.add(fade(rattle(1.3, 1.0, 8), 0.1, 0.2), 7.65, 0.008, 0.3); fx.add(mugt(1.0, 1400), 8.3, 0.010, 0.2)
# 6. still empty
fx.add(glassy(1.0, 1800), 9.12, 0.034, -0.3); fx.add(swish(1.0, 0.4, 8), 9.72, 0.026, -0.3)
for a in (10.2, 10.33, 10.46): fx.add(glassy(1.0, 2300, 0.18), a, 0.014, -0.3)
fx.add(plip(1.0, 640), 10.52, 0.030, -0.2); fx.add(creak(0.25, 1.0, 300, 7), 10.3, 0.010, 0.4)
# 7. chalk
for j, (a, d) in enumerate([(11.02, .16), (11.2, .1), (11.33, .22), (11.6, .12), (11.75, .2), (12.0, .14), (12.17, .22), (12.44, .1), (12.56, .16), (12.75, .2), (12.98, .08)]): fx.add(chalkd(d, 1.0, 20 + j), a, 0.034, -0.15 + 0.05 * j); fx.add(tap(1.0), a, 0.018, -0.1)
fx.add(fade(murmur(1.2, 1.0, 14, 4), 0.2, 0.4), 12.2, 0.014, 0.3)
# 8. the camera goes on its stand
for a in (13.42, 13.80, 14.14): fx.add(ratchet(6, 0.045), a, 0.030, -0.3)
fx.add(creak(0.5, 1.0, 520, 5), 13.55, 0.010, -0.3); fx.add(clink(1.0, 4), 14.24, 0.030, -0.2); fx.add(tap(1.0), 14.27, 0.050, -0.2)
# 9. down the wire
fx.add(zap(0.66, 1.0, 240, 2100), 14.46, 0.050, 0.0); fx.add(whoosh(0.7, 1.0), 14.45, 0.038); fx.add(crton(1.0), 15.12, 0.075, 0.2); fx.add(scan(1.0), 15.14, 0.022, 0.2); fx.add(scan(1.0), 15.24, 0.018, 0.2)
# 10-11. at your desk
fx.add(fade(keys(2.1, 1.0, 11, 7), 0.05, 0.15), 15.5, 0.034, 0.05); fx.add(fade(keys(3.2, 1.0, 12, 6), 0.1, 0.2), 15.55, 0.012, -0.6); fx.add(fade(keys(3.2, 1.0, 13, 6), 0.1, 0.2), 15.55, 0.012, 0.6); fx.add(click(1.0), 16.4, 0.040, 0.2); fx.add(click(0.8), 16.47, 0.030, 0.2); fx.add(scan(1.0), 16.67, 0.016, 0.2); fx.add(scan(1.0), 17.5, 0.014, 0.2)
fx.add(creak(0.35, 1.0, 380, 6), 17.68, 0.024, -0.2); fx.add(fade(murmur(1.2, 1.0, 16, 6), 0.1, 0.2), 17.65, 0.030)
# 12. back and forth, back and forth
for w in range(5):
    k = 0; a = 18.84 + 0.05 * w
    while a < 20.95: fx.add(footstep(0.8 + 0.2 * (k % 2)), a, 0.026, -0.5 + 0.25 * w); a += 0.205 + 0.012 * w; k += 1
fx.add(fade(whoosh(0.9, 1.0)[::-1], 0.1, 0.1), 20.45, 0.030); fx.add(shaped(rustle(0.6, 1.0, 60, 3000, 9000, 5), [(0, 1), (.6, 0)]), 20.8, 0.014)
# 13. a new picture, a little less coffee
for j, a in enumerate((21.27, 21.86, 22.3, 22.7, 23.05)): fx.add(scan(1.0), a, 0.034, 0.05); fx.add(plip(1.0, 1000 - 110 * j), a + 0.10, 0.022, 0.0)
fx.add(scan(1.0), 23.30, 0.02); fx.add(mugt(1.0, 1300), 23.62, 0.045, -0.2); fx.add(mugt(1.0, 1050), 23.72, 0.036, 0.3); fx.add(fade(murmur(0.8, 1.0, 21, 6), 0.05, 0.15), 23.3, 0.030); steps(23.62, 4, 0.115, 0.030, 0.1, lambda v, s: footstep(v), 6)
# 14. the Trojan Room
steps(24.2, 5, 0.42, 0.013, -0.3, lambda v, s: footstep(v), 8); fx.add(swish(1.0, 0.3, 9), 25.0, 0.018, 0.3); fx.add(tap(1.0), 25.42, 0.036, 0.35); fx.add(tap(1.0), 25.56, 0.030, 0.35)
# 15. the pot fills
fx.add(shaped(pour(2.35, 1.0, 5), [(0, .7), (.4, 1), (1.6, .55), (2.35, .15)]), 26.2, 0.042, 0.0); fx.add(shaped(gurgle(2.3, 1.0, 8), [(0, .5), (1.2, 1), (2.3, .3)]), 26.2, 0.026, 0.1); fx.add(fade(hiss(2.0, 1.0), 0.3, 0.5), 26.4, 0.006, 0.1); fx.add(whoosh(1.2, 1.0), 27.0, 0.016)
# 16. going online
fx.add(dialtones(1.25, 1.0, 7), 28.58, 0.020, 0.15); fx.add(fade(keys(0.6, 1.0, 17, 8), 0.03, 0.1), 28.52, 0.018); fx.add(click(1.0), 29.28, 0.030, 0.1); fx.add(scan(1.0), 29.32, 0.016); fx.add(scan(1.0), 29.5, 0.014)
# 17. the world
fx.add(whoosh(1.7, 1.0), 30.0, 0.050)
for j in range(22): a = 30.44 + 0.045 * j; fx.add(zap(0.3, 1.0, 500 + 40 * hsh(j, 2) * 10, 1500 + 900 * hsh(j, 3), 30 + j), a, 0.0048, -0.7 + 1.4 * hsh(j, 4)); fx.add(plip(1.0, 700 + 60 * (j % 9)), a + 0.32 + 0.12 * hsh(j, 6), 0.010, -0.7 + 1.4 * hsh(j, 4))
# 18-19. two rooms far away
fx.add(fade(wind(1.05, 1.0, 40, 380), 0.05, 0.1), 32.0, 0.022, -0.3); fx.add(fade(crackle(1.0, 1.0, 16, 4), 0.05, 0.1), 32.0, 0.014, 0.4); fx.add(fade(murmur(1.0, 1.0, 41, 5), 0.05, 0.1), 32.0, 0.026); fx.add(fade(sea(1.5, 1.0), 0.05, 0.25), 32.95, 0.030, 0.3); fx.add(fade(murmur(1.3, 1.0, 43, 5), 0.05, 0.2), 33.0, 0.026); fx.add(mugt(1.0, 1500), 33.45, 0.012, 0.4)
# 20. at last
fx.add(fade(murmur(1.2, 1.0, 44, 7), 0.1, 0.2), 34.35, 0.026); fx.add(mugt(1.0, 1250), 34.86, 0.038, 0.1); fx.add(glassy(1.0, 1750, 0.5), 34.87, 0.012, 0.1); fx.add(fade(hiss(0.9, 1.0), 0.2, 0.3), 34.45, 0.005, 0.1)
# 21. the museum
fx.add(fade(murmur(3.8, 1.0, 45, 8), 0.4, 0.5), 35.4, 0.024); steps(35.9, 6, 0.47, 0.012, 0.5, lambda v, s: footstep(v), 9); fx.add(fade(crowd(1.6, 0.8, 46, 1.1), 0.4, 0.6), 37.3, 0.008, 0.0)
# 22. the last picture
fx.add(scan(1.0), 39.82, 0.026); fx.add(click(1.0), 40.30, 0.050, 0.1); fx.add(crtoff(1.0), 40.35, 0.075, 0.0)
'''
MUS = '''
def pn(seq, t0, vel=0.3, bt=0.5, pan=0.0, dur=2.6):
    for q, b, v in seq: put(piano(hz(q), dur, vel * v), t0 + b * bt, 1.0, pan)
def pz(seq, t0, vel=0.3, bt=0.5, pan=0.0):
    for q, b, v in seq: put(pizz(hz(q), vel * v), t0 + b * bt, 1.0, pan)
def cl(seq, t0, vel=0.1, bt=0.5, pan=0.2, dur=1.6):
    for q, b, v in seq: put(celesta(hz(q), dur, vel * v), t0 + b * bt, 1.0, pan)
def hn(seq, t0, vel=0.2, bt=0.5, pan=-0.1):
    for q, b, d in seq: put(horn(hz(q), d * bt, vel), t0 + b * bt, 1.0, pan)
def bs(seq, t0, vel=0.2, bt=0.5, pan=0.1):
    for q, b, d in seq: put(bassoon(hz(q), d * bt, vel), t0 + b * bt, 1.0, pan)
def run(t0, t1, notes, vel=0.16, dt=0.125, fn=None, pan=0.2, grow=0.0):
    j = 0; fn = fn or (lambda f, v: harp(f, 1.0, v))
    while t0 + j * dt < t1 - 0.03: a = t0 + j * dt; put(fn(hz(notes[j % len(notes)]), vel * (1 + grow * (a - t0) / (t1 - t0)) * (1 if j % len(notes) == 0 else 0.7)), a, 1.0, pan * (-1) ** j); j += 1
B = 0.46
# 1. the question: five plucked notes over a tiptoeing bass, and one dry bassoon note for an answer
pz([('E2', 0, 1), ('B2', 1, .7), ('E2', 2, .9), ('A#2', 3, .7), ('B2', 4, .8)], 0.05, 0.36, B, -0.2); pz([('B4', 0, 1), ('G4', .5, .8), ('A4', 1, .9), ('F#4', 1.5, .8), ('E4', 2, 1)], 0.05, 0.26, B, 0.25); cl([('B5', 0, 1), ('E5', 2, .8)], 0.05, 0.05, B); bs([('E3', 2.6, .35), ('D#3', 3.05, .35), ('D3', 3.5, .9)], 0.05, 0.22, B); put(pad(['E3', 'B3'], 2.2, 0.10, 0.3, 0.4), 0.0)
# 2. Cambridge: bells and an open window of strings
st(['G2', 'D3', 'B3', 'G4'], 2.52, 1.25, 0.26, 0.18, 0.3, 2000); [put(bell(hz(q), 2.4, 0.09), 2.58 + 0.23 * j, 1.0, 0.4) for j, q in enumerate(('D5', 'B4', 'A4', 'G4', 'D4'))]; hn([('D4', 0, .9), ('G4', 1, 1.6)], 2.6, 0.16, B)
# 3. a frustrating problem: everything slides down
pz([('D3', 0, 1), ('C#3', 1, .9), ('C3', 2, .9), ('B2', 3, 1)], 3.92, 0.34, 0.37, -0.2); bs([('A3', 0, .5), ('G#3', 1, .5), ('G3', 2, .5), ('F#3', 3, 1.0)], 3.95, 0.24, 0.37); cl([('F#5', 1.2, 1), ('D5', 2.2, .8)], 3.95, 0.05, 0.37); put(pad(['D3', 'F#3', 'A3'], 1.5, 0.12, 0.2, 0.4), 3.9)
# 4-5. the climb: the question over and over, a step higher on every floor, faster and faster
for f, (a, d, sh) in enumerate([(5.46, 0.128, 0), (6.10, 0.122, 2), (6.71, 0.116, 4), (7.29, 0.110, 5), (7.84, 0.105, 7), (8.37, 0.100, 9)]):
    for j, q in enumerate(('B3', 'G3', 'A3', 'F#3', 'E3')): put(pizz(hz(q) * 2 ** (sh / 12), 0.26 + 0.014 * f), a + j * d, 1.0, 0.25 * (-1) ** j); (f > 1) and put(pizz(hz(q) * 2 ** (sh / 12 + 1), 0.13), a + j * d, 1.0, -0.2)
    put(pizz(hz('E2') * 2 ** (sh / 12), 0.38), a); put(brushes(0.10, 0.16), a + 2 * d, 1.0, 0.3); (f > 2) and put(timp(hz('E2') * 2 ** (sh / 12 - (1 if sh > 6 else 0)), 0.20), a)
put(tremolo(['B3', 'E4'], 1.6, 0.10, 11, 1900, 1.2, 0.1), 7.4); put(riser(1.2, 0.08, 300, 4200), 7.82)
# 6. nothing. One note, and a sigh from the bassoon
put(piano(hz('E3'), 1.8, 0.26), 9.06); put(piano(hz('B3'), 1.6, 0.16), 9.08); cl([('B5', 0, 1), ('G5', 1, .8), ('F#5', 2, .8)], 9.42, 0.055, 0.40); bs([('G3', 0, .6), ('F#3', .8, .5), ('E3', 1.5, 1.3)], 9.78, 0.22, B)
# 7. the idea: the same notes, turned to rise
st(['C3', 'G3', 'E4'], 10.8, 1.25, 0.20, 0.5, 0.3, 1700); st(['D3', 'A3', 'F#4'], 12.0, 0.6, 0.23, 0.15, 0.2, 1900); st(['G2', 'D3', 'B3', 'G4'], 12.5, 1.0, 0.30, 0.10, 0.4, 2200)
cl([('E5', 0, 1), ('F#5', .5, .8), ('A5', 1, .9), ('G5', 1.5, .9), ('B5', 2, 1.1)], 10.9, 0.075, 0.42); pn([('E4', 0, .8), ('F#4', .5, .7), ('A4', 1, .8), ('G4', 1.5, .8), ('B4', 2, 1)], 10.9, 0.26, 0.42); run(11.8, 12.5, ['G4', 'A4', 'B4', 'D5', 'E5', 'G5'], 0.13, 0.11, None, 0.3, 0.6); hn([('D4', 0, .4), ('G4', .4, .4), ('B4', .8, 1.6)], 12.46, 0.18, 0.5); put(glock(hz('D6'), 1.4, 0.07), 12.5, 1.0, 0.3); put(swell_cym(0.8, 0.06), 11.75)
# 8-9. tinkering, then the signal runs down the wire
pulse(13.36, 14.5, ['E2', 'G2'], 0.20, 800, dr=0.55, hats=0.045); pz([('B3', 0, 1), ('E4', 1, .8), ('D4', 1.5, .8), ('B3', 2.5, .9), ('D4', 3, .8), ('E4', 4, 1)], 13.36, 0.24, 0.25, 0.25)
[put(chip(hz(q), 0.22, 0.10 + 0.007 * j), 14.5 + 0.062 * j, 1.0, -0.5 + 0.1 * j) for j, q in enumerate(('E4', 'G4', 'A4', 'B4', 'D5', 'E5', 'G5', 'A5', 'B5', 'D6'))]; st(['C3', 'G3', 'E4'], 14.45, 0.7, 0.20, 0.3, 0.1, 1900); st(['G2', 'D3', 'B3', 'D4', 'G4'], 15.14, 0.8, 0.30, 0.03, 0.4, 2300); put(glock(hz('G6'), 1.2, 0.08), 15.14, 1.0, 0.2); put(kick(0.24), 15.14)
# 10-11. from your desk: the answer, settled and warm, on a soft pulse
pulse(15.5, 18.75, ['G2', 'G2', 'E2', 'C2'], 0.17, 760, dr=0.5, hats=0.04); st(['G3', 'B3', 'D4'], 15.5, 1.6, 0.16, 0.3, 0.3, 1500); st(['E3', 'B3', 'G4'], 17.1, 0.9, 0.17, 0.2, 0.3, 1600); st(['C3', 'G3', 'E4'], 18.0, 0.8, 0.19, 0.15, 0.2, 1700)
pn([('D4', 0, .7), ('E4', .5, .7), ('G4', 1, .8), ('F#4', 1.5, .7), ('B4', 2, 1), ('A4', 3.5, .8), ('G4', 4, .9), ('E4', 5, .8), ('G4', 5.5, .8), ('A4', 6, 1)], 15.55, 0.24, 0.5, 0.1); hn([('G4', 0, .5), ('A4', .5, .5), ('B4', 1, .9)], 17.6, 0.13, 0.5)
# 12. back and forth: a plucked line that walks up and turns round, until the footprints fade
W = ['E3', 'G3', 'A3', 'B3', 'D4', 'B3', 'A3', 'G3']; [put(pizz(hz(W[j % 8]), 0.27), 18.84 + 0.142 * j, 1.0, -0.4 + 0.2 * (j % 8 if j % 8 < 5 else 8 - j % 8)) for j in range(14)]; [put(pizz(hz(q), 0.32), 18.84 + 0.568 * j) for j, q in enumerate(('E2', 'B2', 'C2', 'G2'))]; [put(brushes(0.09, 0.14), 18.98 + 0.284 * j, 1.0, 0.3) for j in range(7)]; bs([('B3', 0, .4), ('G3', .6, .4), ('A3', 1.2, .4), ('F#3', 1.8, .4), ('E3', 2.4, .7)], 18.9, 0.17, 0.55)
[put(glock(hz(q), 1.0, 0.06), 20.72 + 0.075 * j, 1.0, 0.3) for j, q in enumerate(('B6', 'G6', 'E6', 'D6', 'B5', 'G5'))]
# 13. one note a picture, lower and lower
[(put(harp(hz(a), 1.4, 0.22), t0, 1.0, 0.15), put(celesta(hz(b), 1.2, 0.07), t0, 1.0, -0.2)) for t0, a, b in ((21.28, 'B4', 'B5'), (21.87, 'A4', 'A5'), (22.31, 'G4', 'G5'), (22.71, 'E4', 'E5'), (23.06, 'D4', 'D5'))]; put(pad(['C3', 'G3', 'B3'], 2.0, 0.16, 0.3, 0.3), 21.26); pulse(21.3, 23.2, ['C2', 'D2'], 0.13, 620, dr=0, hats=0.03)
[put(pizz(hz(q), 0.22), 23.34 + 0.09 * j, 1.0, 0.2 * (-1) ** j) for j, q in enumerate(('D3', 'E3', 'F#3', 'G3', 'A3', 'B3', 'C4', 'D4'))]; put(swell_cym(0.75, 0.09), 23.34); put(timp(hz('D2'), 0.22), 23.75)
# 14-15. it gets a name: horns, then the whole room
st(['G2', 'D3', 'B3'], 24.1, 1.1, 0.22, 0.15, 0.3, 1700); st(['E3', 'B3', 'G4'], 25.15, 1.1, 0.23, 0.2, 0.3, 1800); hn([('D4', 0, .5), ('E4', .5, .5), ('G4', 1, .5), ('F#4', 1.5, .5), ('B4', 2, 1.9)], 24.15, 0.21, 0.5); pn([('G3', 0, .7), ('D4', 1, .5), ('B3', 2, .6), ('E3', 2.1, .7), ('B3', 3, .5)], 24.15, 0.20, 0.5, -0.2)
st(['C3', 'G3', 'E4', 'G4'], 26.2, 0.95, 0.31, 0.12, 0.3, 2200); st(['D3', 'A3', 'F#4', 'A4'], 27.1, 0.65, 0.33, 0.08, 0.2, 2400); st(['G2', 'D3', 'G3', 'B3', 'D4', 'B4'], 27.76, 0.95, 0.40, 0.05, 0.45, 2700); hn([('E4', 0, .4), ('G4', .45, .4), ('A4', .9, .8), ('A4', 1.8, .35), ('B4', 2.2, .6), ('D5', 3.05, 1.8)], 26.22, 0.25, 0.5); run(26.25, 27.75, ['C4', 'E4', 'G4', 'B4', 'G4', 'E4'], 0.14, 0.125, None, 0.35, 0.5); put(timp(hz('G2'), 0.34), 27.77); put(cymbal(0.07, 2.0), 27.78); put(swell_cym(1.2, 0.10), 26.55); low(['G3', 'D4'], 27.76, 0.9, 0.10, 'a', 0.15, 0.4)
# 16. going online: the pulse comes back, brighter
pulse(28.52, 30.0, ['E2', 'C2', 'D2'], 0.20, 1100, dr=0.6, hats=0.06); [put(chip(hz(('E4', 'B4', 'G4', 'D5', 'B4', 'E5')[j % 6]), 0.16, 0.075 + 0.004 * j), 28.52 + 0.125 * j, 1.0, 0.4 * (-1) ** j) for j in range(12)]; put(riser(1.3, 0.12, 250, 5200), 28.72); st(['E3', 'B3', 'G4'], 28.5, 0.9, 0.17, 0.3, 0.2, 1600); st(['D3', 'A3', 'F#4'], 29.35, 0.65, 0.23, 0.15, 0.1, 2000)
# 17. the whole world
put(boom(2.4, 0.34, 55, 30), 30.04); st(['G2', 'D3', 'G3', 'B3', 'D4', 'G4'], 30.04, 0.95, 0.30, 0.05, 0.3, 2600); st(['E3', 'B3', 'E4', 'G4', 'B4'], 31.0, 0.95, 0.38, 0.08, 0.3, 2700); hn([('D4', 0, .4), ('E4', .45, .4), ('G4', .9, .4), ('F#4', 1.35, .4), ('B4', 1.8, 1.0), ('D5', 2.9, 1.0)], 30.06, 0.22, 0.5); run(30.06, 31.95, ['G4', 'B4', 'D5', 'G5', 'D5', 'B4'], 0.15, 0.105, None, 0.4, 0.5); low(['G3', 'B3', 'D4'], 30.06, 1.7, 0.13, 'a', 0.2, 0.4); put(cymbal(0.09, 2.2), 30.06); pulse(30.04, 31.95, ['G1', 'E2'], 0.16, 1000, dr=0.6, hats=0.06)
# 18-19. two postcards: bells in the snow, a plucked dance by the sea
cl([('B5', 0, 1), ('D6', .5, .8), ('G5', 1, .9), ('B5', 1.5, .8)], 32.02, 0.10, 0.5, 0.2, 1.2); [put(jingle(0.5, 5 + j), 32.02 + 0.25 * j, 0.05, 0.4) for j in range(4)]; st(['C3', 'G3', 'E4'], 32.0, 0.85, 0.24, 0.1, 0.2, 1900)
pz([('A3', 0, 1), ('E4', .5, .8), ('C4', .75, .8), ('E4', 1.25, .9), ('D3', 1.6, 1), ('A3', 2.0, .8), ('F#4', 2.25, .9)], 33.02, 0.28, 0.5, 0.2); [put(wood(hz(q), 0.5, 0.14), 33.02 + 0.125 * j, 1.0, -0.3) for j, q in enumerate(('E5', 'C5', 'A4', 'C5', 'E5', 'G5', 'F#5', 'D5', 'A4'))]; st(['A2', 'E3', 'C4'], 33.0, 0.6, 0.22, 0.05, 0.2, 1800); st(['D3', 'A3', 'F#4'], 33.7, 0.6, 0.24, 0.05, 0.2, 1900); put(swell_cym(0.7, 0.07), 33.6)
# 20-21. a full mug, and what it started: the answer, complete, warm
pn([('G3', 0, .8), ('D4', .02, .6), ('B4', .04, .9), ('A4', 1, .7), ('G4', 1.5, .8)], 34.36, 0.27, 0.5); st(['G2', 'D3', 'B3'], 34.34, 1.1, 0.18, 0.2, 0.3, 1500)
st(['C3', 'G3', 'E4'], 35.46, 0.9, 0.24, 0.15, 0.3, 1800); st(['D3', 'A3', 'F#4'], 36.32, 0.8, 0.27, 0.12, 0.3, 2000); st(['E3', 'B3', 'G4'], 37.1, 0.75, 0.29, 0.1, 0.2, 2200); st(['D3', 'A3', 'C4', 'F#4'], 37.8, 0.4, 0.30, 0.06, 0.1, 2300); st(['G2', 'D3', 'G3', 'B3', 'D4', 'G4'], 38.18, 1.3, 0.36, 0.06, 0.9, 2400)
hn([('E4', 0, .5), ('G4', .5, .5), ('B4', 1, .7), ('A4', 1.75, .5), ('F#4', 2.3, .5), ('A4', 2.8, .5), ('B4', 3.3, .9), ('C5', 4.2, .4), ('A4', 4.65, .7), ('B4', 5.45, 2.2)], 35.48, 0.19, 0.5); run(35.5, 38.15, ['G4', 'B4', 'E5', 'D5', 'B4', 'G4'], 0.10, 0.125, None, 0.35, 0.6); pn([('C3', 0, .8), ('G3', .5, .5), ('D3', 1.72, .8), ('A3', 2.2, .5), ('E3', 3.28, .8), ('B3', 3.8, .5), ('D3', 4.68, .8), ('G2', 5.44, 1), ('D4', 5.46, .7), ('G4', 5.48, .8)], 35.48, 0.24, 0.5, -0.15); put(timp(hz('G2'), 0.26), 38.18); put(swell_cym(1.3, 0.09), 36.95); put(glock(hz('B5'), 1.5, 0.06), 38.2, 1.0, 0.3)
# 22. the last picture: the question once more on a piano, a held breath as the screen goes dark, and the answer
pn([('B4', 0, .9), ('G4', .5, .7), ('A4', 1, .8), ('F#4', 1.5, .7)], 39.35, 0.24, 0.46, 0.05); put(pad(['C3', 'G3'], 1.0, 0.12, 0.3, 0.25), 39.2); put(piano(hz('G2'), 3.0, 0.24), 40.98); put(piano(hz('D3'), 3.0, 0.16), 41.0); put(piano(hz('B3'), 3.0, 0.18), 41.02); put(piano(hz('G4'), 3.0, 0.24), 41.04, 1.0, 0.1); cl([('G5', 0, 1), ('B5', .5, .8), ('D6', 1, .7)], 41.08, 0.045, 0.3)
'''
P2 = P2.replace('48.4', '42.0'); P3 = P3.replace('48.4', '42.0').replace('v_db - 13 - m_db', 'v_db - 11.8 - m_db').replace("load('narration.mp3')", "load('narration.wav')")
i = P3.index('IN = [('); j = P3.index('amb = reverb')
P3 = P3[:i] + """COR = [(-0.3, 2.7, 1), (8.95, 10.85, 1), (13.2, 15.55, 1), (24.0, 28.6, 1), (34.2, 35.6, 1)]; bed(air(60, 420), COR, 0.0060, 0.2); bed(air(110, 240), COR, 0.0022, -0.2)   # the corridor and its strip lights
OUT = [(2.45, 4.0, 1), (5.3, 7.7, .7)]; bed(air(70, 650), OUT, 0.0070, -0.35); bed(air(90, 1400), OUT, 0.0045, 0.35)
OFF = [(3.8, 5.5, 1), (10.7, 13.4, 1), (15.4, 18.9, 1), (21.2, 24.15, 1), (28.4, 30.1, 1), (32.0, 34.4, .8), (39.0, 41.9, .8)]; bed(air(60, 420), OFF, 0.0055, 0.2); bed(air(300, 900), OFF, 0.0022, -0.25); bed(air(105, 150), OFF, 0.0020, 0.1)   # computer fans
STR = [(7.5, 9.1, 1), (18.7, 21.35, .7)]; bed(air(80, 700), STR, 0.0055, 0.0)
MUSM = [(35.3, 39.3, 1)]; bed(air(50, 500), MUSM, 0.0070, 0.0); SPC = [(29.9, 32.1, 1)]; bed(air(40, 200), SPC, 0.0080, 0.0)
""" + P3[j:]
open('body_main.py', 'w').write(HEAD + P1 + SFX + P2 + MUS + P3)

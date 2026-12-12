# ---------------- shared SFX (same as the castle short) ----------------
def squeak(vel=1.0, dur=0.22, f=1250):  # wheelbarrow wheel squeak
    n = int(dur * SR); t = tt(n); fr = f * (1 + 0.25 * np.sin(np.pi * t / dur))
    ph = np.cumsum(fr) / SR; x = np.sin(2 * np.pi * ph) + 0.4 * np.sin(4 * np.pi * ph)
    return vel * norm(filt(x, 600, 4000, 2)) * np.sin(np.pi * t / dur) ** 2
def footstep(vel=1.0, soft=True):
    n = int(0.12 * SR); t = tt(n)
    x = filt(nz(n), 100, 1400 if soft else 3000) * np.exp(-t * 45) + 0.5 * np.sin(2 * np.pi * 80 * t) * np.exp(-t * 60)
    return vel * norm(x) * np.minimum(1, t / 0.002)
def crackle(dur, vel=1.0, rate=22, seed=12):  # wood fire
    r = np.random.default_rng(seed); n = int(dur * SR); x = 0.35 * filt(r.standard_normal(n), 80, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.8 * tt(n)))
    for _ in range(int(rate * dur)):
        m = int(r.uniform(0.003, 0.02) * SR); i = r.integers(0, n - m); x[i:i + m] += r.uniform(0.3, 1.2) * filt(r.standard_normal(m), 1500, 9000) * np.exp(-tt(m) * 400)
    return vel * norm(x)
def lark(vel=1.0, dur=1.6, seed=1):
    r = np.random.default_rng(seed); n = int(dur * SR); x = np.zeros(n); tm = 0.0
    while tm < dur - 0.08:
        m = int(r.uniform(0.025, 0.07) * SR); u = tt(m) / (m / SR); f0 = r.uniform(2600, 5200); f1 = f0 * r.uniform(0.7, 1.4)
        ph = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * u) / SR; i = int(tm * SR)
        if i + m < n: x[i:i + m] += np.sin(ph) * np.sin(np.pi * u) * r.uniform(0.4, 1)
        tm += m / SR + r.uniform(0.01, 0.06)
    return vel * norm(x)
def crickets(dur, vel=1.0, seed=2, f=4400):
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for k in range(3):
        fk = f * r.uniform(0.92, 1.08); rate = r.uniform(14, 18); burst = r.uniform(0.25, 0.5)
        gate = (np.sin(2 * np.pi * rate * t + r.uniform(0, 6)) > 0.3) * (((t * r.uniform(1.4, 2.1) + r.uniform(0, 1)) % 1) < burst)
        x += np.sin(2 * np.pi * fk * t) * filt(gate.astype(float), None, 300, 2)
    return vel * norm(x)
def seal_press(vel=1.0):  # wax seal: a soft squash and a dull knock
    n = int(0.4 * SR); t = tt(n)
    x = 0.8 * np.sin(2 * np.pi * np.cumsum(140 * (1 + 0.8 * np.exp(-t * 30))) / SR) * np.exp(-t * 20) + 0.5 * filt(nz(n), 300, 2500) * np.exp(-t * 25)
    return vel * norm(x)
def rustle(dur, vel=1.0, rate=90, lo=2500, hi=10000, seed=6):  # light paper / dry grass rustle
    r = np.random.default_rng(seed); n = int(dur * SR); x = 0.25 * filt(r.standard_normal(n), lo, hi)
    g = int(0.01 * SR)
    for _ in range(int(rate * dur)):
        i = r.integers(0, n - g); x[i:i + g] += r.uniform(0.2, 1) * filt(r.standard_normal(g), lo, hi) * np.exp(-tt(g) * 400)
    return vel * norm(x)
def step_times(t0, t1, dist, stride):
    res, nxt = [], stride * 0.5
    for k in np.linspace(0, 1, 2000):
        s = dist * (k * k / 0.3 if k < 0.15 else 1 - (1 - k) ** 2 / 0.3 if k > 0.85 else (k - 0.075) / 0.85)
        if s >= nxt: res.append(t0 + k * (t1 - t0)); nxt += stride
    return res

# ---------------- instruments for this short ----------------
def zither(f, dur=2.4, vel=1.0, bright=1.0, bend=0.0):
    """plucked long zither: additive string partials, a nail-pluck click, a slight pitch settle and a late, gentle vibrato"""
    n = int(dur * SR); t = tt(n)
    fr = f * (1 + 0.006 * np.exp(-t * 25) + bend * np.clip((t - 0.25) / 0.25, 0, 1)) * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * t) * np.clip((t - 0.4) / 0.4, 0, 1))
    ph = 2 * np.pi * np.cumsum(fr) / SR; x = np.zeros(n)
    for k in range(1, 11):
        if f * k > 11000: break
        x += (1 / k ** 1.15) * (bright if k > 3 else 1) * np.sin(k * ph + rng.uniform(0, 6)) * np.exp(-t * (2.0 + 1.3 * k))
    x += 0.22 * filt(nz(n), 2000, 9000) * np.exp(-t * 120)
    return vel * norm(x) * np.minimum(1, t / 0.0015)
def xun(f, dur, vel=1.0, vib=0.007, att=0.09):
    """clay vessel flute: a hollow, breathy tone, mostly fundamental with a little 3rd harmonic"""
    n = int(dur * SR); t = tt(n); v = 1 + vib * np.sin(2 * np.pi * 4.8 * t) * np.clip((t - 0.3) / 0.4, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * v) / SR
    x = np.sin(ph) + 0.08 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph) + 0.16 * filt(nz(n), f * 0.7, f * 2.5)
    return vel * norm(filt(x * (1 + 0.06 * np.sin(2 * np.pi * 2.1 * t)), 80, 4000, 2)) * seg(n, att, min(0.2, dur * 0.35))
def bronze(f, dur=3.5, vel=1.0):
    """bronze chime bell: inharmonic partials (with the two-tone minor third), long ring, a mallet tick"""
    n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for r, a, d in [(0.5, 0.3, 1.0), (1.0, 1.0, 1.5), (1.19, 0.5, 1.9), (2.0, 0.35, 2.8), (2.92, 0.28, 3.8), (4.2, 0.18, 5.5), (5.4, 0.1, 7.0)]:
        x += a * np.sin(2 * np.pi * f * r * t + rng.uniform(0, 6)) * np.exp(-t * d)
    x += 0.35 * filt(nz(n), 1500, 7000) * np.exp(-t * 80)
    return vel * norm(x) * np.minimum(1, t / 0.001)
def drum(vel=1.0, f=62, dur=1.1):  # big barrel drum
    n = int(dur * SR); t = tt(n)
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.6 * np.exp(-t * 22))) / SR) * np.exp(-t * 4.5) + 0.5 * filt(nz(n), 60, 900) * np.exp(-t * 25) + 0.2 * filt(nz(n), 1500, 5000) * np.exp(-t * 90)
    return vel * norm(x) * np.minimum(1, t / 0.0008)
def rim(vel=1.0, p=1.0):  # small high drum / wood clack
    n = int(0.15 * SR); t = tt(n)
    x = np.sin(2 * np.pi * 720 * p * t) * np.exp(-t * 60) + 0.6 * np.sin(2 * np.pi * 1210 * p * t) * np.exp(-t * 80) + 0.3 * filt(nz(n), 2000, 8000) * np.exp(-t * 200)
    return vel * norm(x)
def sparkle(dur, vel=1.0, notes=('D6', 'F6', 'G6', 'A6', 'C7', 'D7')):  # a cascade of tiny bells, pentatonic
    x = np.zeros(int(dur * SR) + int(1.6 * SR))
    for k in range(int(dur * 14)):
        b = bell(hz(notes[(k * 2) % len(notes)]), 1.2, 0.6); i = int(k / 14 * SR); x[i:i + len(b)] += b * (0.5 + 0.5 * (k % 2))
    return vel * norm(x)

# ---------------- SFX for this short ----------------
def hoe_hit(vel=1.0):  # iron blade into packed earth, then a hollow clay knock: something hard down there
    n = int(0.7 * SR); t = tt(n)
    thud = np.sin(2 * np.pi * np.cumsum(95 * (1 + 0.5 * np.exp(-t * 40))) / SR) * np.exp(-t * 20) + 0.9 * filt(nz(n), 150, 2500) * np.exp(-t * 30)
    knock = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * d) for f, a, d in [(640, 1, 38), (1130, 0.7, 48), (1720, 0.45, 60), (2650, 0.3, 80)])
    ring = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in [(2900, 0.22, 30), (4100, 0.12, 40)])
    return vel * norm(thud + 0.9 * knock + ring) * np.minimum(1, t / 0.0005)
def dirt(dur=0.35, vel=1.0, lo=200, hi=4000):  # soil sliding and tumbling
    n = int(dur * SR); t = tt(n); x = filt(nz(n), lo, hi) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 31 * t + 2 * np.sin(2 * np.pi * 5 * t))))
    return vel * norm(x) * seg(n, 0.01, dur * 0.6)
def brush_stroke(vel=1.0, dur=0.28):
    n = int(dur * SR); t = tt(n); return vel * norm(filt(nz(n), 2500, 9000)) * np.sin(np.pi * t / dur) ** 2
def trowel(vel=1.0, dur=0.3):  # steel scraping through soil
    n = int(dur * SR); t = tt(n); am = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 45 * t))
    return vel * norm(filt(nz(n), 900, 6000) * am + 0.3 * np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 12)) * np.sin(np.pi * t / dur) ** 1.5
def clay_set(vel=1.0):  # a clay fragment set down on a straw mat
    n = int(0.35 * SR); t = tt(n)
    x = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * d) for f, a, d in [(310, 1, 30), (540, 0.6, 40), (890, 0.35, 55)])
    x += 0.7 * filt(nz(n), 300, 3000) * np.exp(-t * 50) + 0.3 * filt(nz(n), 3000, 9000) * np.exp(-t * 25)
    return vel * norm(x) * np.minimum(1, t / 0.0006)
def tink(vel=1.0):  # a small bronze arrowhead
    n = int(0.4 * SR); t = tt(n)
    return vel * norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in [(3200, 1, 18), (5100, 0.6, 25), (7400, 0.3, 35)])) * np.minimum(1, t / 0.0004)
def creak(vel=1.0, dur=0.35, f=380):  # rope over a wooden pulley
    n = int(dur * SR); t = tt(n); g = (np.sin(2 * np.pi * 34 * t) > 0.2).astype(float)
    x = filt(g * np.sin(2 * np.pi * f * (1 + 0.15 * t / dur) * t), 250, 2500, 2) + 0.2 * filt(nz(n), 800, 3000)
    return vel * norm(x) * np.sin(np.pi * t / dur)
def rumble(dur, vel=1.0):
    n = int(dur * SR); t = tt(n); return vel * norm(filt(nz(n), 22, 140, 2) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.7 * t))) * seg(n, 0.3, 0.6)
def drip(vel=1.0):  # a water drop in a cave
    n = int(0.25 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(900 + 1400 * t / 0.05) / SR) * np.exp(-t * 30)) * np.minimum(1, t / 0.001)
def fwump(vel=1.0):  # a warm light glowing on
    n = int(0.8 * SR); t = tt(n); return vel * norm(filt(nz(n), 80, 600) * np.minimum(1, t / 0.15) * np.exp(-t * 4))

# ================= SCORE: original, D minor pentatonic (zither, clay flute, bronze bells, strings, drums) =================
mus = Bus()
E = 0.375                       # an eighth at 80 bpm
ST = {'Dm': ['D3', 'A3', 'D4', 'F4'], 'Bb': ['A#2', 'F3', 'A#3', 'D4'], 'C': ['C3', 'G3', 'C4', 'E4'], 'F': ['F2', 'C3', 'F3', 'A3'], 'Gm': ['G2', 'D3', 'G3', 'A#3'],
      'Am': ['A2', 'E3', 'A3', 'C4'], 'A': ['A2', 'E3', 'A3', 'C#4'], 'F6': ['F2', 'C3', 'F3', 'A3', 'D4'], 'Dsus': ['D3', 'G3', 'A3', 'D4']}
ZA = {'Dm': ['D3', 'A3', 'C4', 'D4', 'F4', 'A4'], 'Bb': ['A#2', 'F3', 'A#3', 'D4', 'F4', 'D4'], 'C': ['C3', 'G3', 'C4', 'D4', 'G4', 'D4'], 'F': ['F2', 'C3', 'F3', 'A3', 'C4', 'A3'],
      'Gm': ['G2', 'D3', 'G3', 'A#3', 'D4', 'A#3'], 'Am': ['A2', 'E3', 'A3', 'C4', 'E4', 'C4'], 'A': ['A2', 'E3', 'A3', 'C#4', 'E4', 'C#4'], 'F6': ['F2', 'C3', 'F3', 'A3', 'D4', 'A3'], 'Dsus': ['D3', 'A3', 'D4', 'G4', 'A4', 'G4']}
def zarp(at, end, chord, gain, step=E, pan=-0.25, up=1, bright=0.9):
    for k, x in enumerate(np.arange(at, end - 0.03, step)):
        f = hz(ZA[chord][k % 6]) * (2 if up == 2 and k % 6 >= 3 else 1)
        mus.add(zither(f, 1.8, 0.75 + 0.25 * (k % 6 == 0), bright), x, gain, pan=pan)
def chords(seq, end, gain, att=0.4, rel=0.5, bright=1500, z=0.0, step=E, up=1):
    for i, (at, c) in enumerate(seq):
        e = seq[i + 1][0] if i + 1 < len(seq) else end
        mus.add(strings(ST[c], e - at + 0.3, 1.0, att, rel, bright), at, gain)
        if z: zarp(at, e, c, z, step, up=up)
def flute(notes, gain, pan=0.15, oct_strings=0.0):
    for at, nm, d in notes:
        mus.add(xun(hz(nm), d * 1.04), at, gain, pan=pan)
        if oct_strings: mus.add(strings([nm], d + 0.2, 1.0, 0.08, 0.25, 2600), at, oct_strings)
def bells(notes, gain, pan=0.2):
    for at, nm in notes: mus.add(bronze(hz(nm), 3.2), at, gain, pan=pan)

# --- 0-3.75  spring 1974, a field, a well: warm, curious ---
mus.add(pad(['D2', 'A2', 'D3'], 4.2, 1.0, 0.8, 0.8), 0.0, 0.13)
chords([(0.0, 'Dm'), (1.64, 'Bb'), (2.84, 'C')], 3.85, 0.1, 0.6, 0.4, 1300, z=0.16)
flute([(0.3, 'D5', 0.5), (0.85, 'C5', 0.3), (1.2, 'A4', 0.4), (1.64, 'D5', 0.7), (2.4, 'F5', 0.4), (2.84, 'G5', 0.75)], 0.14)
bells([(0.25, 'D5')], 0.06)
# --- 3.75-7.45  the hoe strikes: tension, a hit, then wonder ---
mus.add(strings(['A2', 'E3', 'A3'], 1.1, 1.0, 0.7, 0.1, 1100, 0.012), 3.74, 0.13)
mus.add(riser(0.85, 1.0, 250, 4500), 3.88, 0.05)
for x in [3.86, 4.24, 4.52]: mus.add(zither(hz('A3'), 0.6, 0.7, 0.4), x, 0.12, pan=-0.2)
HIT = 4.72
mus.add(boom(2.0, 0.8, 60, 30), HIT, 0.26); mus.add(drum(1.0, 55, 1.6), HIT, 0.16); mus.add(bronze(hz('D3'), 3.0), HIT, 0.09)
mus.add(pad(['D2', 'A2'], 1.4, 1.0, 0.05, 1.0), HIT, 0.08)
for x, nm in [(5.25, 'A5'), (5.6, 'D6'), (5.95, 'C6')]: mus.add(zither(hz(nm), 1.4, 0.5, 0.5), x, 0.07, pan=0.3)
mus.add(strings(['D3', 'A3', 'E4', 'F4', 'A4'], 2.0, 1.0, 0.6, 0.6, 2200), 5.65, 0.15)
mus.add(sparkle(0.6, 1.0), 5.7, 0.05, pan=0.2); mus.add(bronze(hz('A4'), 3.0), 6.15, 0.08, pan=0.15)
flute([(6.3, 'A4', 0.45), (6.8, 'D5', 0.6)], 0.12)
# --- 7.45-9.75  the finds: light, one note per piece ---
chords([(7.45, 'F'), (8.5, 'Dm')], 9.8, 0.09, 0.3, 0.3, 1400)
for x, nm in zip([7.7, 8.1, 8.5, 8.9, 9.25], ['A4', 'C5', 'D5', 'F5', 'G5']): mus.add(zither(hz(nm), 1.6, 1.0, 0.9), x, 0.13, pan=0.15)
for x in np.arange(7.45, 9.7, E * 2): mus.add(zither(hz('D3'), 1.0, 0.6, 0.5), x, 0.06, pan=-0.3)
# --- 9.75-11.95  life-sized: the soldier appears in gold ---
chords([(9.75, 'Bb'), (10.54, 'F'), (11.3, 'C')], 12.0, 0.14, 0.4, 0.5, 2200, z=0.1, step=E / 2, up=2)
mus.add(riser(0.8, 1.0, 600, 7000), 9.85, 0.04); mus.add(sparkle(0.8, 1.0), 9.95, 0.05, pan=-0.2)
bells([(10.54, 'F5'), (10.98, 'D5')], 0.07)
flute([(10.6, 'A5', 0.35), (10.98, 'G5', 0.9)], 0.11)
# --- 11.95-14.95  but they had no idea: a question, then unease ---
for x, nm in [(12.04, 'D4'), (12.48, 'F4'), (12.82, 'G4'), (13.3, 'A4'), (13.8, 'C5')]: mus.add(zither(hz(nm), 1.3, 0.9, 0.8), x, 0.12, pan=0.2)
mus.add(strings(ST['Gm'], 1.0, 1.0, 0.5, 0.3, 1100), 13.2, 0.08); mus.add(strings(ST['A'], 1.2, 1.0, 0.3, 0.2, 1300), 14.02, 0.11)
mus.add(drum(0.6, 60, 1.0), 14.02, 0.08); mus.add(riser(0.95, 1.0, 200, 3000), 14.0, 0.05)
# --- 14.95-18.1  beneath the earth: low and dark, lights in the corridors ---
mus.add(boom(2.4, 0.8, 55, 28), 15.0, 0.24); mus.add(drum(1.0, 50, 1.8), 15.0, 0.14)
mus.add(strings(['D2', 'A2', 'D3', 'F3'], 3.3, 1.0, 0.4, 0.6, 900), 14.95, 0.17)
mus.add(pad(['D1', 'D2'], 3.3, 1.0, 0.3, 0.6), 14.95, 0.1)
bells([(16.34, 'D3'), (17.22, 'A2')], 0.09, pan=-0.1)
flute([(15.7, 'D4', 0.55), (16.35, 'F4', 0.5), (16.98, 'G4', 0.3), (17.3, 'D4', 0.75)], 0.12, pan=-0.1)
# --- 18.1-20.15  the archaeologists: a working pulse ---
chords([(18.1, 'Dm'), (19.42, 'C')], 20.2, 0.09, 0.2, 0.2, 1500, z=0.14)
for k, x in enumerate(np.arange(18.1, 20.1, E * 2)): mus.add(drum(0.55 + 0.1 * (k % 2 == 0), 70, 0.7), x, 0.09); mus.add(rim(0.5), x + E, 0.03, pan=0.3)
mus.add(riser(0.9, 1.0, 300, 6000), 19.25, 0.05)
# --- 20.15-25.5  thousands of warriors, massive formations: the full ensemble ---
BIG = [(20.12, 'Dm'), (21.2, 'Bb'), (21.92, 'F'), (22.46, 'C'), (23.28, 'Dm'), (23.88, 'Bb'), (24.42, 'C'), (25.1, 'Dm')]
chords(BIG, 25.6, 0.17, 0.15, 0.35, 2400, z=0.12, step=E / 2, up=2)
for at, c in BIG: mus.add(strings([ST[c][0][:-1] + ('1' if c in ('F', 'Bb') else '2')], 0.75, 1.0, 0.03, 0.3, 500), at, 0.12)
mus.add(boom(2.2, 0.9, 58, 30), 20.12, 0.28); bells([(20.12, 'D4'), (23.28, 'A4'), (25.1, 'D5')], 0.08)
for k, x in enumerate(np.arange(20.12, 25.4, E * 2)):
    mus.add(drum(0.9 if k % 4 == 0 else 0.65, 58 if k % 4 == 0 else 66, 1.0), x, 0.14); mus.add(rim(0.6, 1.0 + 0.1 * (k % 2)), x + E, 0.035, pan=-0.3)
flute([(20.6, 'A4', 0.55), (21.2, 'D5', 0.28), (21.48, 'F5', 0.4), (21.92, 'C5', 0.5), (22.46, 'G5', 0.75), (23.28, 'A5', 0.55), (23.88, 'F5', 0.5), (24.42, 'G5', 0.65), (25.1, 'D5', 0.5)], 0.13, oct_strings=0.06)
mus.add(riser(0.5, 1.0, 400, 8000), 21.95, 0.05); mus.add(rev_cymbal(0.9, 1.0), 23.55, 0.05); mus.add(boom(1.6, 0.6, 62, 34), 24.42, 0.14)
# --- 25.5-29.2  every face different: lighter, a bell on each word ---
chords([(25.5, 'Dm'), (26.46, 'F'), (27.2, 'C'), (28.02, 'Gm'), (28.76, 'A')], 29.3, 0.1, 0.2, 0.3, 1700, z=0.12)
for x in np.arange(25.5, 29.1, E * 4): mus.add(drum(0.5, 68, 0.8), x, 0.07)
bells([(26.86, 'A4'), (28.02, 'C5'), (28.9, 'D5')], 0.08, pan=0.25)
# --- 29.2-32.2  back 2,000 years: the workshop ---
for k, x in enumerate(np.arange(29.3, 30.9, 0.07)): mus.add(zither(hz(['D6', 'C6', 'A5', 'G5', 'F5', 'D5', 'C5', 'A4', 'G4', 'F4', 'D4', 'C4', 'A3', 'G3', 'F3', 'D3', 'C3', 'A2', 'G2', 'F2', 'D2', 'C2', 'A1'][min(k, 22)]), 1.0, 0.5, 0.7), x, 0.06, pan=-0.3 + 0.6 * k / 22)
mus.add(rev_cymbal(1.6, 1.0), 29.35, 0.05); mus.add(drum(0.9, 52, 1.6), 30.95, 0.12)
chords([(30.52, 'Dm'), (31.54, 'Am')], 32.3, 0.09, 0.5, 0.4, 1300, z=0.1, step=E * 2)
flute([(30.52, 'D5', 0.25), (30.8, 'F5', 0.6), (31.54, 'E5', 0.3), (31.9, 'C5', 0.4)], 0.13)
bells([(30.8, 'D4')], 0.06)
# --- 32.2-36.0  the tomb of the first emperor: slow, majestic ---
chords([(32.2, 'Dm'), (32.96, 'Bb'), (33.86, 'F'), (34.24, 'C'), (35.02, 'Dm')], 36.1, 0.16, 0.4, 0.6, 1600)
for at, c in [(32.2, 'Dm'), (32.96, 'Bb'), (33.86, 'F'), (34.24, 'C'), (35.02, 'Dm')]: mus.add(strings([ST[c][0][:-1] + ('1' if c in ('F', 'Bb') else '2')], 0.9, 1.0, 0.05, 0.4, 500), at, 0.12)
for x in [32.2, 32.96, 33.86, 34.24]: mus.add(drum(0.7, 56, 1.2), x, 0.11)
flute([(32.5, 'A4', 0.4), (32.96, 'D5', 0.8), (33.86, 'F5', 0.35), (34.24, 'G5', 0.7), (35.02, 'A5', 0.9)], 0.13, oct_strings=0.05)
mus.add(boom(2.2, 0.8, 58, 30), 35.02, 0.22); mus.add(drum(1.0, 50, 1.8), 35.02, 0.15); bells([(35.02, 'D4'), (35.44, 'A3')], 0.1)
# --- 36.0-39.75  for centuries, buried: time turning ---
chords([(36.0, 'Dsus'), (37.28, 'Bb'), (38.36, 'Gm'), (38.9, 'Dm')], 39.8, 0.15, 0.5, 0.5, 1300)
for k, x in enumerate(np.arange(36.0, 39.7, E * 2)): mus.add(zither(hz(['D4', 'A4', 'G4', 'A4'][k % 4]), 1.2, 0.6, 0.6), x, 0.1, pan=0.25)
mus.add(riser(3.2, 1.0, 200, 5000), 36.15, 0.03); bells([(38.9, 'D3')], 0.07)
# --- 39.75-41.45  waiting to be discovered: hush, the strike, light ---
mus.add(pad(['D3', 'A3'], 0.8, 1.0, 0.3, 0.3), 39.7, 0.07)
for x, nm in [(39.8, 'A5'), (40.05, 'D6')]: mus.add(zither(hz(nm), 1.0, 0.5, 0.5), x, 0.06, pan=0.2)
HIT2 = 40.36
mus.add(boom(2.4, 0.9, 60, 30), HIT2, 0.26); mus.add(drum(1.0, 55, 1.6), HIT2, 0.14); bells([(HIT2, 'D5'), (HIT2 + 0.02, 'A4')], 0.1)
mus.add(sparkle(0.9, 1.0), HIT2 + 0.05, 0.06); mus.add(strings(ST['F6'] + ['A4'], 1.4, 1.0, 0.05, 0.5, 2600), HIT2, 0.16)
# --- 41.45-44.6  today: warm resolution ---
chords([(41.45, 'F'), (42.6, 'C'), (43.45, 'F6')], DUR, 0.17, 0.5, 1.0, 1700, z=0.14, step=E)
flute([(41.7, 'C5', 0.5), (42.25, 'D5', 0.4), (42.65, 'F5', 0.7), (43.45, 'D5', 1.2)], 0.16)
bells([(41.7, 'F5'), (43.45, 'D5')], 0.07)
mus.add(pad(['F2', 'C3', 'F3'], 3.2, 1.0, 0.6, 1.2), 41.45, 0.1)
music = reverb(mus.y, 2.6, 0.3, seed=5)

# ================= SOUND EFFECTS (synced to the picture) =================
fx = Bus()
# 1. the well crew: shovel scoops and the rope over the pulley
for k in range(4): fx.add(dirt(0.4, 1.0), (k + 0.3) / 0.9, 0.03, pan=0.35)
for k in range(6): fx.add(creak(0.8, 0.3, 360 + 20 * (k % 2)), k / 1.6 + 0.1, 0.012, pan=-0.25)
# 2. the strike: swing, hit, soil, brushing
fx.add(whoosh(0.32, 0.8), 4.42, 0.03)
fx.add(hoe_hit(1.0), HIT, 0.17); fx.add(dirt(0.6, 1.0, 150, 3000), HIT + 0.02, 0.05)
fx.add(dirt(0.25, 0.7), 5.3, 0.02, pan=-0.2)  # knee settles in the soil
for x in [5.25, 5.6, 5.95]: fx.add(brush_stroke(0.9), x, 0.025, pan=0.1)
fx.add(dirt(0.8, 0.6, 300, 5000), 5.3, 0.02)
for k in range(6): fx.add(filt(creak(0.6, 0.3, 360), None, 900), 3.75 + k / 1.6 + 0.1, 0.006, pan=-0.3)
# 3. the finds set down on the mat, and a bronze arrowhead
for x in [7.7, 8.1, 8.5, 8.9, 9.25]: fx.add(clay_set(1.0), x, 0.08, pan=rng.uniform(-0.2, 0.2))
fx.add(tink(0.9), 9.47, 0.03, pan=0.25)
# 5. the head turned over in the farmers' hands
for x in [12.3, 13.4, 14.4]: fx.add(dirt(0.5, 0.6, 400, 3000) * np.hanning(int(0.5 * SR)), x, 0.01, pan=-0.25)
# 6. into the earth: rumble, the corridor lamps, drips
fx.add(rumble(1.8, 1.0), 14.95, 0.08)
for k, x in enumerate([15.1, 15.25, 15.4]): fx.add(fwump(1.0), x, 0.03, pan=[-0.4, 0.0, 0.4][k])
for x in [16.2, 17.1, 17.75]: fx.add(drip(0.8), x, 0.01, pan=rng.uniform(-0.5, 0.5))
# 7. the dig: brushes, a trowel, footsteps, a basket set down
for x in np.arange(18.15, 20.1, np.pi / 8): fx.add(brush_stroke(0.7, 0.22), x, 0.014, pan=-0.15)
for x in np.arange(18.3, 20.1, np.pi / 5.5): fx.add(trowel(0.8), x, 0.014, pan=0.2)
for x in np.arange(18.35, 19.85, np.pi / 7.5): fx.add(footstep(0.6), x, 0.025, pan=0.3)
# 8-10. the pit: camera moves through air
fx.add(whoosh(1.2, 1.0), 21.4, 0.02); fx.add(whoosh(2.2, 1.0), 22.5, 0.025)
for x in [26.6, 27.9, 28.5]: fx.add(whoosh(0.45, 0.7), x, 0.01)
# 11. the workshop: tool scraping clay, a brush, footsteps with a basket
for x in np.arange(29.4, 32.2, np.pi / 4.2): fx.add(trowel(0.5, 0.35), x, 0.008, pan=-0.3)
for x in np.arange(29.3, 32.2, np.pi / 6): fx.add(brush_stroke(0.6, 0.2), x, 0.01, pan=0.15)
for x in np.arange(29.3, 32.2, np.pi / 7.2): fx.add(footstep(0.5), x, 0.018, pan=-0.45)
# 13. the centuries pass: a sweep each day, crickets each night
for x in [36.25, 37.5, 38.75]: fx.add(whoosh(0.9, 0.8), x - 0.3, 0.018)
for x in [36.75, 38.0, 39.25]: fx.add(crickets(0.5, 1.0, int(x * 10), 4500) * seg(int(0.5 * SR), 0.1, 0.2), x, 0.006, pan=0.3)
# 14. the strike again, from below
fx.add(whoosh(0.3, 0.9), 40.08, 0.035); fx.add(hoe_hit(1.0), HIT2, 0.19); fx.add(dirt(0.7, 1.0, 150, 3500), HIT2 + 0.02, 0.06)
# 15. the hall: phone cameras (the bun guy's at 43.0)
fx.add(shutter(1.0), 43.0, 0.11, pan=-0.15)
for x, p in [(41.95, 0.4), (42.7, -0.5), (44.1, 0.3)]: fx.add(shutter(0.7), x, 0.04, pan=p)
for x in [41.8, 42.35, 43.6, 44.2]: fx.add(footstep(0.5), x, 0.015, pan=rng.uniform(-0.5, 0.5))
# overlay graphics
EV = json.load(open('events.json'))
for e in EV:
    k, at = e['kind'], e['t']
    if k == 'title': fx.add(sparkle(0.35, 1.0), at, 0.02, pan=0.1)
    elif k == 'hdr': fx.add(whoosh(0.35, 0.8), at - 0.18, 0.015)
    elif k == 'roll': fx.add(whoosh(e['dur'] + 0.3, 1.0), at - 0.1, 0.02)
    elif k == 'ctr': fx.add(click(0.7, 0.02, 800, 5000), at, 0.015, pan=-0.4)
    elif k == 'tick': fx.add(rim(0.25 if e.get('soft') else 0.5, 1.6), at, 0.012 if e.get('soft') else 0.02, pan=-0.4)
    elif k == 'chip': fx.add(paper(0.6, 0.25), at, 0.012)
    elif k == 'card': fx.add(paper(0.7, 0.3), at, 0.015)
    elif k == 'seal': fx.add(seal_press(1.0), at, 0.07, pan=0.3)
    elif k == 'scale': fx.add(whoosh(0.4, 0.7), at, 0.012, pan=0.3)
    elif k == 'pin': fx.add(click(0.6, 0.015, 1500, 7000), at, 0.015); fx.add(bell(hz('A6'), 0.8, 0.5), at + 0.3, 0.008)
    elif k == 'flash': fx.add(whoosh(0.6, 1.0), at, 0.02)
    elif k == 'end': fx.add(paper(0.7, 0.4), at - 0.1, 0.02)
fx.y = reverb(fx.y, 1.0, 0.1, seed=7)

# ================= AMBIENCE (per scene, crossfaded at the cuts) =================
amb = np.zeros((2, N)); t_all = tt(N); F = 0.3
def span_env(a, b, v=1.0):
    p = [(a, v)] if a <= 0 else [(a, 0), (a + F, v)]
    p += [(b, v), (b + F, 0)] if b < DUR else [(DUR, v)]
    return env_pts(p)
def bed(x_st, spans, gain): amb[:] += x_st * sum(span_env(*sp) for sp in spans) * gain
wind = np.stack([norm(filt(nz(N), 120, 2000)), norm(filt(nz(N), 120, 2000))]) * (0.65 + 0.35 * np.sin(2 * np.pi * 0.19 * t_all) * np.sin(2 * np.pi * 0.06 * t_all + 1))
bed(wind, [(0, 3.75, 1.0), (3.75, 7.45, 0.35), (7.45, 14.95, 1.0), (14.95, 18.1, 0.35), (18.1, 29.2, 0.7), (29.2, 32.2, 0.6), (32.2, 36.0, 1.5), (36.0, 39.75, 0.7), (39.75, 41.45, 0.3)], 0.03)
larks = np.zeros((2, N))
for k, x in enumerate(np.arange(0.3, DUR - 1.5, 1.6)):
    l = lark(1.0, 1.3, 70 + k); i = int(x * SR); larks[:, i:i + len(l)] += pan_st(l, -0.6 if k % 2 else 0.5)
bed(larks, [(0, 3.75, 1.0), (7.45, 14.95, 1.0), (29.2, 32.2, 0.6)], 0.009)
room = np.stack([norm(filt(nz(N), 40, 400)), norm(filt(nz(N), 40, 400))])
bed(room, [(3.75, 7.45, 0.8), (14.95, 18.1, 1.0), (36.0, 39.75, 0.7), (39.75, 41.45, 0.9)], 0.02)
fire = np.stack([crackle(DUR, 1.0, 22, 12), crackle(DUR, 1.0, 20, 13)])
bed(fire, [(29.2, 32.2, 1.0)], 0.014)
crowd = reverb(np.stack([murmur(DUR, 1.0, 3, 8), murmur(DUR, 1.0, 4, 8)]), 2.0, 0.4, seed=9)
bed(crowd, [(41.45, DUR, 1.0)], 0.045)

# ================= MIX =================
voice = load('narration.mp3')[:N]; voice = np.pad(voice, (0, N - len(voice)))
hop = 441; fr = N // hop; rms = np.sqrt((voice[:fr * hop].reshape(fr, hop) ** 2).mean(1))
act = np.clip((20 * np.log10(rms + 1e-6) + 42) / 14, 0, 1); env = np.zeros(fr); y = 0
for i, a in enumerate(act): y += (0.5 if a > y else 0.035) * (a - y); env[i] = y
duckv = np.interp(np.arange(N), np.arange(fr) * hop, env)
def level(x):
    m = x if x.ndim == 1 else x.mean(0); a = np.abs(m); return 20 * np.log10(np.sqrt((m[a > 1e-4] ** 2).mean()) + 1e-9)
v_db = level(voice); m_db = level(music)
music_g = 10 ** ((v_db - 14 - m_db) / 20)        # music ~14 dB under the voice in the gaps, ~18 dB under while he speaks
mix = np.stack([voice, voice]) * 0.95 + music * music_g * (1 - 0.38 * duckv) + fx.y * (1 - 0.2 * duckv) + amb * (1 - 0.25 * duckv)
fo = int(0.6 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
sc = 0.89 / pk
np.savez('stems.npz', music=(music * music_g * (1 - 0.38 * duckv) * sc).astype(np.float32), fx=(fx.y * sc).astype(np.float32), amb=(amb * sc).astype(np.float32), voice=(voice * 0.95 * sc).astype(np.float32))
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')

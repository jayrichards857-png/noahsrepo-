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
# ---------------- instruments for this short: a 1940s spy-thriller palette ----------------
def pizz(f, vel=1.0, dur=0.55):  # pizzicato string: a damped pluck with a woody body
    x = pluck(f, dur, 0.28, 0.986); n = len(x); t = tt(n)
    x = x + 0.25 * np.sin(2 * np.pi * f * t) * np.exp(-t * 9)
    return vel * norm(filt(x, 60, 3500, 2)) * seg(n, 0.001, 0.12)
def clar(f, dur, vel=1.0, vib=0.006, att=0.045):  # clarinet: odd harmonics, a little breath, late vibrato
    n = int(dur * SR); t = tt(n); v = 1 + vib * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.25) / 0.3, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * v) / SR
    x = np.sin(ph) + 0.42 * np.sin(3 * ph) + 0.22 * np.sin(5 * ph) + 0.1 * np.sin(7 * ph) + 0.06 * np.sin(2 * ph) + 0.05 * filt(nz(n), f, 4 * f)
    return vel * norm(filt(x, 90, 4200, 2)) * seg(n, att, min(0.12, dur * 0.3))
def brass(notes, dur, vel=1.0, att=0.06, rel=0.3, bright=2600, vib=0.003):  # brass section: saw ensemble that opens up on the attack
    n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for nm in notes:
        f = hz(nm) if isinstance(nm, str) else nm
        for det in (-0.003, 0.0, 0.0035):
            v = 1 + vib * np.sin(2 * np.pi * (5.0 + det * 300) * t + rng.uniform(0, 6)) * np.clip((t - 0.2) / 0.3, 0, 1)
            ph = np.cumsum(f * (1 + det) * v) / SR; x += 2 * (ph % 1) - 1
    dark = filt(x, 50, bright * 0.3, 2); brt = filt(x, 50, bright, 2)
    b = np.minimum(1, t / att) * (0.5 + 0.5 * np.exp(-t / 0.3))
    y = dark + (brt - dark) * b
    e = np.minimum(1, t / att) * np.minimum(1, np.maximum(0, (dur - t) / rel))
    return vel * norm(y) * e
def mute_tp(f, dur, vel=1.0):  # cup-muted trumpet: nasal, narrow band
    x = brass([f], dur, 1.0, 0.03, min(0.2, dur * 0.4), 4200, 0.005)
    return vel * norm(filt(x, 650, 3400, 2))
def snare(vel=1.0, dur=0.28):
    n = int(dur * SR); t = tt(n)
    x = filt(nz(n), 1500, 9000) * np.exp(-t * 17) + 0.55 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 30) + 0.3 * np.sin(2 * np.pi * 330 * t) * np.exp(-t * 40)
    return vel * norm(x) * np.minimum(1, t / 0.0006)
def sroll(dur, v0=0.2, v1=1.0, rate=26):  # snare roll, crescendo from v0 to v1
    x = np.zeros(int((dur + 0.3) * SR))
    for k, at in enumerate(np.arange(0, dur, 1 / rate)):
        s = snare(1.0, 0.12) * (v0 + (v1 - v0) * at / dur) * (0.85 + 0.15 * (k % 2)); i = int(at * SR); x[i:i + len(s)] += s
    return x
def cymbal(vel=1.0, dur=2.6):
    n = int(dur * SR); t = tt(n); x = filt(nz(n), 2500, 14000) * np.exp(-t * 1.6)
    x += 0.25 * sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * 2.5) for f in (3120, 4470, 5530, 7210))
    return vel * norm(x) * np.minimum(1, t / 0.002)
def brush_swish(vel=1.0, dur=0.3):
    n = int(dur * SR); t = tt(n); return vel * norm(filt(nz(n), 2500, 9000)) * np.sin(np.pi * t / dur) ** 2
def rim(vel=1.0, p=1.0):  # small high drum / wood clack
    n = int(0.15 * SR); t = tt(n)
    x = np.sin(2 * np.pi * 720 * p * t) * np.exp(-t * 60) + 0.6 * np.sin(2 * np.pi * 1210 * p * t) * np.exp(-t * 80) + 0.3 * filt(nz(n), 2000, 8000) * np.exp(-t * 200)
    return vel * norm(x)
def tick(vel=1.0):  # clock tick / woodblock
    return rim(vel, 2.2) * 0.8

# ---------------- SFX for this short ----------------
def thunk(vel=1.0, f=120):  # rubber stamp onto paper over a wooden desk
    n = int(0.35 * SR); t = tt(n)
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 40))) / SR) * np.exp(-t * 22) + 0.6 * filt(nz(n), 300, 3000) * np.exp(-t * 45)
    x += 0.4 * sum(np.sin(2 * np.pi * fk * t) * np.exp(-t * d) for fk, d in [(420, 40), (760, 55)])
    return vel * norm(x) * np.minimum(1, t / 0.0006)
def latch(vel=1.0):  # two brass catches
    x = np.zeros(int(0.12 * SR)); a = click(1.0, 0.01, 2500, 9000); b = click(0.8, 0.01, 2000, 8000)
    x[:len(a)] += a; x[int(0.045 * SR):int(0.045 * SR) + len(b)] += b; return vel * x
def creak(vel=1.0, dur=0.35, f=380):
    n = int(dur * SR); t = tt(n); g = (np.sin(2 * np.pi * 34 * t) > 0.2).astype(float)
    x = filt(g * np.sin(2 * np.pi * f * (1 + 0.15 * t / dur) * t), 250, 2500, 2) + 0.2 * filt(nz(n), 800, 3000)
    return vel * norm(x) * np.sin(np.pi * t / dur)
def leather(dur=0.4, vel=1.0):  # a stiff leather creak
    return vel * norm(filt(creak(1.0, dur, 300), 200, 2500))
def chain_rattle(dur, vel=1.0, rate=60, seed=4):
    r = np.random.default_rng(seed); n = int(dur * SR); x = np.zeros(n)
    for _ in range(int(rate * dur)):
        m = int(0.04 * SR); i = r.integers(0, max(1, n - m)); tm = tt(m); f0 = r.uniform(2500, 6500)
        x[i:i + m] += r.uniform(0.3, 1) * np.sin(2 * np.pi * f0 * tm) * np.exp(-tm * 120)
    return vel * norm(x) * seg(n, 0.01, 0.05)
def engine(dur, rate=7.0, f=48, vel=1.0, lp=700, seed=1):  # a slow single-cylinder "put-put" (fishing boat)
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for at in np.arange(0, dur, 1 / rate):
        m = int(0.09 * SR); tm = tt(m); i = int(at * SR)
        p = np.sin(2 * np.pi * f * tm) * np.exp(-tm * 30) + 0.6 * filt(r.standard_normal(m), 80, lp) * np.exp(-tm * 40)
        L = min(m, n - i); x[i:i + L] += p[:L] * r.uniform(0.8, 1)
    return vel * norm(filt(x, 30, lp))
def diesel(dur, vel=1.0, f=36):  # submarine diesels on the surface: a deep, throbbing rumble
    n = int(dur * SR); t = tt(n); x = filt(nz(n), 25, 220, 2) * (0.6 + 0.4 * np.sin(2 * np.pi * 9.5 * t) ** 2) + 0.4 * np.sin(2 * np.pi * f * t) * (0.7 + 0.3 * np.sin(2 * np.pi * 9.5 * t))
    return vel * norm(x)
def drone(dur, vel=1.0, f=92):  # piston aircraft overhead: beating propellers
    n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for k, d in enumerate((0, 0.012, -0.009)):
        ph = np.cumsum(f * (1 + d) * (1 - 0.04 * t / dur)) / SR; x += (2 * (ph % 1) - 1) * (1 + 0.2 * k)
    return vel * norm(filt(x, 60, 1400, 2) + 0.3 * filt(nz(n), 100, 900))
def splash(vel=1.0, dur=0.6, lo=250, hi=6500):
    n = int(dur * SR); t = tt(n); return vel * norm(filt(nz(n), lo, hi) * np.exp(-t * 7) * np.minimum(1, t / 0.006) + 0.3 * filt(nz(n), 60, 300) * np.exp(-t * 12))
def clank(vel=1.0):  # a boot on a steel ramp
    n = int(0.25 * SR); t = tt(n)
    x = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * d) for f, a, d in [(180, 1, 25), (520, 0.5, 30), (1340, 0.3, 45), (2210, 0.2, 60)]) + 0.4 * filt(nz(n), 200, 3000) * np.exp(-t * 60)
    return vel * norm(x) * np.minimum(1, t / 0.0006)
def far_boom(vel=1.0):  # naval guns far off: a soft low thump with a long tail
    return vel * filt(boom(2.6, 1.0, 50, 26), None, 380, 2)
def scrape(dur, vel=1.0):  # a wooden block pushed across a painted board
    n = int(dur * SR); t = tt(n); am = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 17 * t + 2 * np.sin(2 * np.pi * 3 * t)))
    return vel * norm(filt(nz(n), 500, 4000) * am) * seg(n, 0.06, 0.12)
def church_bell(f, vel=1.0, dur=4.0):
    n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for r, a, d in [(0.5, 0.5, 0.6), (1.0, 1.0, 0.9), (1.2, 0.45, 1.3), (1.5, 0.3, 1.5), (2.0, 0.4, 1.9), (2.51, 0.2, 2.6), (3.0, 0.15, 3.0)]:
        x += a * np.sin(2 * np.pi * f * r * t + rng.uniform(0, 6)) * np.exp(-t * d)
    return vel * norm(x) * np.minimum(1, t / 0.002)

# ================= SCORE: original, D minor (pizzicato strings, clarinet, muted trumpet, brass, snare, timpani) =================
mus = Bus()
Q = 0.625; E = Q / 2            # 96 bpm
ST = {'Dm': ['D3', 'A3', 'D4', 'F4'], 'Bb': ['A#2', 'F3', 'A#3', 'D4'], 'Gm': ['G2', 'D3', 'G3', 'A#3'], 'A': ['A2', 'E3', 'A3', 'C#4'], 'A7': ['A2', 'E3', 'G3', 'C#4'],
      'C': ['C3', 'G3', 'C4', 'E4'], 'F': ['F2', 'C3', 'F3', 'A3'], 'Eb': ['D#3', 'A#3', 'D#4', 'G4'], 'D': ['D3', 'A3', 'D4', 'F#4'], 'G': ['G2', 'D3', 'G3', 'B3'],
      'Bm': ['B2', 'F#3', 'B3', 'D4'], 'Bbm': ['A#2', 'F3', 'A#3', 'C#4'], 'Dsus': ['D3', 'G3', 'A3', 'D4']}
PZ = {'Dm': ['D3', 'A3', 'D4', 'A3', 'F3', 'A3', 'D4', 'A3'], 'Bb': ['A#2', 'F3', 'A#3', 'F3', 'D3', 'F3', 'A#3', 'F3'], 'Gm': ['G2', 'D3', 'G3', 'D3', 'A#2', 'D3', 'G3', 'D3'],
      'A': ['A2', 'E3', 'A3', 'E3', 'C#3', 'E3', 'A3', 'E3'], 'A7': ['A2', 'E3', 'G3', 'E3', 'C#3', 'E3', 'G3', 'E3'], 'Eb': ['D#3', 'A#3', 'D#4', 'A#3', 'G3', 'A#3', 'D#4', 'A#3'],
      'D': ['D3', 'A3', 'D4', 'A3', 'F#3', 'A3', 'D4', 'A3'], 'F': ['F2', 'C3', 'F3', 'C3', 'A2', 'C3', 'F3', 'C3'], 'C': ['C3', 'G3', 'C4', 'G3', 'E3', 'G3', 'C4', 'G3']}
def pz(at, end, chord, gain, step=E, pan=-0.3, low=False):
    for k, x in enumerate(np.arange(at, end - 0.02, step)):
        f = hz(PZ[chord][k % 8]) / (2 if low else 1)
        mus.add(pizz(f, 0.75 + 0.25 * (k % 4 == 0)), x, gain, pan=pan)
def strs(seq, end, gain, att=0.4, rel=0.5, bright=1500):
    for i, (at, c) in enumerate(seq):
        e = seq[i + 1][0] if i + 1 < len(seq) else end
        mus.add(strings(ST[c], e - at + 0.3, 1.0, att, rel, bright), at, gain)
def melody(fn, notes, gain, pan=0.15):
    for at, nm, d in notes: mus.add(fn(hz(nm), d * 1.04), at, gain, pan=pan)
def hit(at, chord, gain=0.16, timp_note='D2', dur=1.6, crash=0.0):
    mus.add(brass(ST[chord], dur, 1.0, 0.03, 0.8, 3000), at, gain); mus.add(timp(hz(timp_note), 1.0, 1.8), at, gain * 0.9)
    if crash: mus.add(cymbal(1.0, 2.6), at, crash)

# --- 0-4.45  the office: a secret plan ... a dead man ---
mus.add(pad(['D2', 'A2'], 4.6, 1.0, 0.6, 0.8), 0.0, 0.1)
pz(0.0, 3.4, 'Dm', 0.11); mus.add(bell(hz('D6'), 2.0, 0.6), 0.25, 0.04, pan=0.2)
melody(clar, [(0.95, 'A4', 0.3), (1.28, 'D5', 0.3), (1.6, 'F5', 0.6), (2.25, 'E5', 0.3), (2.55, 'D5', 0.3), (2.85, 'C#5', 0.5)], 0.1)
mus.add(rev_cymbal(0.8, 1.0), 2.62, 0.035)
mus.add(brass(ST['Bbm'], 1.4, 1.0, 0.04, 0.9, 1800), 3.4, 0.14); mus.add(timp(hz('A#1'), 1.0, 1.8), 3.4, 0.14)  # "dead man"
mus.add(strings(['A#2', 'F3', 'C#4'], 1.2, 1.0, 0.3, 0.5, 1100), 3.45, 0.08)
# --- 4.45-6.95  London, 1943: a horn call over a brushed snare ---
mus.add(brass(['D3', 'A3'], 1.4, 1.0, 0.08, 0.6, 2200), 4.72, 0.1); mus.add(brass(['A3', 'D4'], 0.9, 1.0, 0.06, 0.5, 2400), 5.4, 0.08)
pz(4.45, 6.95, 'Dm', 0.09)
for x in np.arange(4.45, 6.9, Q): mus.add(brush_swish(0.8, 0.28), x, 0.02, pan=0.2); mus.add(snare(0.35), x + E, 0.025, pan=0.2)
strs([(4.45, 'Dm'), (5.7, 'Gm')], 7.0, 0.07, 0.3, 0.3, 1200)
# --- 6.95-10.5  British intelligence: the spy theme (clarinet over walking pizzicato) ---
for at, c in [(6.95, 'Dm'), (8.2, 'Gm'), (9.45, 'A7')]: pz(at, at + 1.25 if at < 9.4 else 10.5, c, 0.11)
strs([(6.95, 'Dm'), (8.2, 'Gm'), (9.45, 'A7')], 10.55, 0.07, 0.4, 0.3, 1300)
melody(clar, [(7.1, 'D5', 0.3), (7.42, 'F5', 0.3), (7.74, 'A5', 0.55), (8.36, 'G#5', 0.3), (8.68, 'A5', 0.3), (9.0, 'F5', 0.4), (9.45, 'E5', 0.3), (9.76, 'C#5', 0.3), (10.07, 'E5', 0.4)], 0.11)
mus.add(bell(hz('A5'), 1.6, 0.6), 7.8, 0.04, pan=-0.2)   # "strangest"
mus.add(brass(ST['A7'], 1.2, 1.0, 0.25, 0.5, 2000), 9.3, 0.08); mus.add(timp(hz('A1'), 0.7, 1.2), 9.74, 0.08)
# --- 10.5-15.55  a fake identity: a clock-like pulse, a roll ... and the stamp on "Martin" ---
for x in np.arange(10.5, 14.5, Q): mus.add(tick(0.7), x, 0.03, pan=0.35)
for at, c in [(10.5, 'Dm'), (11.75, 'Bb'), (13.0, 'Gm')]: pz(at, at + 1.25, c, 0.1, pan=-0.25)
pz(14.25, 14.58, 'A', 0.1, pan=-0.25)
strs([(10.5, 'Dm'), (11.75, 'Bb'), (13.0, 'Gm'), (13.9, 'A')], 14.6, 0.06, 0.5, 0.2, 1100)
melody(mute_tp, [(11.2, 'D5', 0.3), (11.52, 'E5', 0.3), (11.84, 'F5', 0.7), (12.6, 'E5', 0.3), (12.9, 'D5', 0.6)], 0.08)
mus.add(sroll(0.95, 0.15, 0.9), 13.63, 0.05, pan=0.15)
STAMP = 14.58
hit(STAMP, 'D', 0.17, 'D2', 1.4, crash=0.04)          # "Major William Martin": the identity is real now
mus.add(strings(ST['D'] + ['A4'], 1.2, 1.0, 0.04, 0.7, 2400), STAMP, 0.11)
# --- 15.55-18.65  false documents: low tremolo, the lid comes down ---
trem = strings(['D2', 'A2', 'D3'], 3.2, 1.0, 0.5, 0.4, 900); trem *= 0.7 + 0.3 * np.sign(np.sin(2 * np.pi * 9 * tt(len(trem))))
mus.add(filt(trem, 40, 1200), 15.55, 0.12)
for x in np.arange(15.6, 17.7, 2 * E): mus.add(pizz(hz('D2'), 0.8), x, 0.08, pan=-0.2)
melody(clar, [(16.5, 'F4', 0.4), (16.96, 'E4', 0.4), (17.44, 'D4', 0.3)], 0.09, pan=0.1)
LID = 17.8
mus.add(timp(hz('D2'), 1.0, 1.6), LID, 0.13); mus.add(brass(ST['Gm'], 0.9, 1.0, 0.03, 0.6, 1700), LID, 0.1)
strs([(18.0, 'Eb')], 18.75, 0.07, 0.3, 0.3, 1200)
# --- 18.65-22.4  the fake plan: a march builds to "Greece" ... "instead of Sicily" ---
for k, x in enumerate(np.arange(18.65, 21.55, E)):
    mus.add(snare(0.45 + 0.25 * (k % 4 == 0) + 0.15 * (k % 2 == 0)), x, 0.03 + 0.015 * x / 21.6, pan=0.2)
for at, c in [(18.65, 'Dm'), (19.9, 'Bb')]: pz(at, at + 1.25, c, 0.1)
pz(20.5, 21.6, 'Bb', 0.1)
melody(lambda f, d: brass([f], d, 1.0, 0.05, 0.25, 2800), [(18.95, 'D4', 0.3), (19.26, 'F4', 0.3), (19.57, 'A4', 0.6), (20.14, 'G4', 0.3)], 0.1, pan=-0.1)
hit(20.5, 'Bb', 0.13, 'A#1', 1.0)                       # "Greece"
mus.add(riser(0.55, 1.0, 300, 6000), 21.05, 0.04)
hit(21.62, 'A', 0.16, 'A1', 1.6, crash=0.05)            # "Sicily"
mus.add(strings(ST['A7'], 1.1, 1.0, 0.05, 0.6, 2000), 21.62, 0.09)
# --- 22.4-25.2  off Huelva: night water, then the dawn ---
mus.add(pad(['D2', 'A2', 'E3'], 1.6, 1.0, 0.4, 0.9), 22.3, 0.11)
for x, nm in [(22.75, 'A5'), (23.15, 'E5'), (23.55, 'F5')]: mus.add(bell(hz(nm), 1.8, 0.5), x, 0.04, pan=0.3)
strs([(23.5, 'F'), (24.2, 'C')], 25.25, 0.09, 0.7, 0.4, 1500)
melody(clar, [(23.3, 'A4', 0.45), (23.78, 'C5', 0.4), (24.2, 'E5', 0.3), (24.54, 'D5', 0.6)], 0.09)  # "discovered ... Spain"
mus.add(pad(['F2', 'C3'], 2.0, 1.0, 0.6, 0.6), 23.4, 0.07)
# --- 25.2-27.85  Madrid: the letter is opened and photographed ---
for at, c in [(25.2, 'Gm'), (26.45, 'A')]: pz(at, at + 1.25, c, 0.1, step=E, pan=-0.35, low=True)
for x in np.arange(25.2, 27.8, Q): mus.add(tick(0.55), x + E, 0.022, pan=0.3)
melody(clar, [(25.5, 'G4', 0.3), (25.82, 'A#4', 0.3), (26.14, 'A4', 0.4)], 0.08)
FL = 26.62
mus.add(rev_cymbal(0.55, 1.0), FL - 0.55, 0.04); mus.add(brass(['D#4', 'E4', 'A#4'], 0.8, 1.0, 0.02, 0.6, 3200), FL, 0.09)  # the flash: a cluster sting
mus.add(strings(['A2', 'E3', 'G3', 'C#4'], 1.2, 1.0, 0.3, 0.4, 1400), 26.9, 0.08)
# --- 27.85-32.65  German high command: the deception works, forces move ---
for k, x in enumerate(np.arange(27.85, 32.6, Q)): mus.add(timp(hz('D2') if k % 2 == 0 else hz('A1'), 0.55, 0.9), x, 0.06)
for at, c in [(27.85, 'Dm'), (29.1, 'Eb'), (30.35, 'Dm'), (31.6, 'A')]: pz(at, at + 1.25 if at < 31.5 else 32.6, c, 0.1)
strs([(27.85, 'Dm'), (29.1, 'Eb'), (30.35, 'Gm'), (31.6, 'A7')], 32.7, 0.08, 0.4, 0.4, 1400)
melody(lambda f, d: brass([f], d, 1.0, 0.05, 0.3, 2400), [(28.48, 'D3', 0.4), (28.86, 'F3', 0.5), (29.4, 'D#3', 0.8), (30.24, 'D3', 0.35), (30.6, 'F3', 0.35), (30.95, 'A3', 0.6), (31.6, 'C#4', 0.9)], 0.11, pan=-0.05)
for k, x in enumerate(np.arange(30.3, 32.6, E)): mus.add(snare(0.4 + 0.2 * (k % 2 == 0)), x, 0.03, pan=0.2)
mus.add(sroll(0.8, 0.1, 0.8), 31.85, 0.05, pan=0.15)
# --- 32.65-35.85  Sicily, 10 July: held breath, then the ramp and the fanfare ---
mus.add(strings(['A2', 'E3', 'A3'], 1.4, 1.0, 0.2, 0.3, 1100), 32.6, 0.08); mus.add(riser(1.25, 1.0, 200, 5000), 32.95, 0.04)
mus.add(sroll(1.2, 0.1, 0.9), 33.25, 0.055, pan=0.15)
RAMP = 34.45
hit(RAMP, 'D', 0.2, 'D2', 1.8, crash=0.07)
FAN = [(RAMP, 'D'), (35.08, 'G'), (35.4, 'A')]
strs(FAN, 36.0, 0.12, 0.03, 0.4, 2600)
melody(lambda f, d: brass([f, f / 2], d, 1.0, 0.03, 0.2, 3200), [(34.45, 'A4', 0.3), (34.75, 'D5', 0.3), (35.08, 'F#5', 0.3), (35.4, 'E5', 0.45)], 0.11, pan=0.0)
for k, x in enumerate(np.arange(34.45, 35.85, E)): mus.add(snare(0.5 + 0.3 * (k % 2 == 0)), x, 0.035, pan=0.2)
# --- 35.85-43  Huelva today: the theme again, in D major, to rest ---
strs([(35.85, 'Bm'), (37.1, 'G'), (38.16, 'A'), (39.44, 'D'), (40.45, 'G'), (41.4, 'D')], DUR, 0.12, 0.7, 1.2, 1500)
mus.add(pad(['D2', 'A2', 'D3'], 7.2, 1.0, 1.0, 1.6), 35.85, 0.08)
melody(mute_tp, [(36.3, 'F#4', 0.5), (36.85, 'B4', 0.5), (37.4, 'D5', 0.75), (38.2, 'C#5', 0.4), (38.62, 'B4', 0.35), (39.0, 'A4', 0.4), (39.44, 'A4', 1.1)], 0.085)
for k, x in enumerate(np.arange(35.85, 39.4, E * 2)): mus.add(pizz(hz(['B2', 'F#3', 'D3', 'F#3'][k % 4] if x < 37.1 else ['G2', 'D3', 'B2', 'D3'][k % 4] if x < 38.16 else ['A2', 'E3', 'C#3', 'E3'][k % 4]), 0.6), x, 0.06, pan=-0.3)
mus.add(bell(hz('D6'), 2.4, 0.6), 39.44, 0.045, pan=0.2); mus.add(timp(hz('D2'), 0.6, 2.0), 39.44, 0.07)
mus.add(brass(['D3', 'A3', 'D4', 'F#4'], 2.6, 1.0, 0.5, 1.6, 1400), 40.45, 0.07)
melody(clar, [(40.6, 'A4', 0.45), (41.1, 'D5', 0.5), (41.65, 'F#5', 1.2)], 0.07)
music = reverb(mus.y, 2.4, 0.28, seed=5)

# ================= SOUND EFFECTS (synced to the picture) =================
fx = Bus()
# 1. the office: the narrator's world (the clock is in the ambience)
# 2. Whitehall: the bus far down the road, people walking past
fx.add(filt(diesel(2.6, 1.0, 40), 30, 500) * seg(int(2.6 * SR), 0.6, 0.8), 4.45, 0.02, pan=-0.1)
for k, x in enumerate(np.arange(4.55, 6.9, 0.27)): fx.add(footstep(0.6, soft=False), x, 0.012 + 0.008 * (k % 3 == 0), pan=[-0.5, 0.4, -0.2][k % 3])
fx.add(beep(420, 0.22, 1.0) + 0.6 * beep(560, 0.22, 1.0), 5.95, 0.006, pan=0.5)   # a far taxi horn
# 3. the file is opened
fx.add(paper(0.9, 0.45), 6.98, 0.035, pan=-0.1); fx.add(rustle(0.8, 0.6), 8.1, 0.01, pan=-0.2)
# 4. the stamp: inked on the pad, then onto the card
fx.add(thunk(0.6, 150), 12.8, 0.04, pan=-0.2); fx.add(paper(0.5, 0.2), 11.0, 0.012)
fx.add(thunk(1.0, 110), STAMP, 0.13, pan=0.05); fx.add(paper(0.6, 0.15), STAMP + 0.01, 0.025)
# 5. the letter slides into the case; the lid is pushed over and falls shut; a pat
fx.add(paper(0.8, 0.5), 16.3, 0.035, pan=0.1); fx.add(leather(0.35, 0.8), 17.2, 0.025, pan=0.1)
fx.add(thunk(1.0, 85), LID, 0.12, pan=0.1); fx.add(latch(1.0), LID + 0.04, 0.05, pan=0.1); fx.add(thunk(0.5, 140), 17.96, 0.03, pan=0.1)
fx.add(chain_rattle(0.3, 0.6), LID + 0.02, 0.012, pan=0.25)
# 6. the pointer taps the map
fx.add(rim(0.6, 1.4), 19.0, 0.02, pan=0.2); fx.add(rim(0.7, 1.4), 21.55, 0.025, pan=-0.15)
# 7. the sea: the submarine's diesels fade as it dives; bubbles; gulls and the fishing boat come with the morning
d = diesel(1.8, 1.0); d *= np.linspace(1, 0, len(d)) ** 1.5; fx.add(d, 22.4, 0.05, pan=-0.3)
fx.add(bubbles(1.0, 0.8, 20), 22.9, 0.012, pan=-0.3); fx.add(whoosh(1.0, 0.6), 22.85, 0.012, pan=-0.3)
eng = engine(1.75, 6.5, 46, 1.0); eng *= np.linspace(0.15, 1, len(eng)); fx.add(eng, 23.45, 0.05, pan=-0.35)
for x, p in [(24.35, 0.4), (24.85, -0.2)]: fx.add(gull(0.9, 0.45), x, 0.012, pan=p)
fx.add(splash(0.5, 0.5, 400, 4000), 24.95, 0.012, pan=-0.2)
# 8. Madrid: the shutter, and the flash
fx.add(shutter(1.0), FL - 0.02, 0.06, pan=0.05); fx.add(flash_whine(0.8, 0.45), FL - 0.45, 0.015); fx.add(click(0.9, 0.03, 200, 3000), FL, 0.05)
fx.add(paper(0.6, 0.3), 25.35, 0.015, pan=0.1)
# 9. the map: pieces pushed across the board, a shuffle step each
for a, b, p in [(29.6, 30.9, -0.3), (30.3, 31.7, 0.35)]:
    fx.add(scrape(b - a, 0.9), a, 0.03, pan=p); fx.add(footstep(0.5), a + 0.55, 0.015, pan=p); fx.add(footstep(0.4), b - 0.1, 0.012, pan=p)
# 10. Sicily: the craft runs in, the ramp chains, the ramp drops, men wade out, aircraft overhead, guns far off
eng2 = engine(2.0, 11, 52, 1.0, 900, seed=3); eng2 *= np.concatenate([np.ones(int(1.2 * SR)), np.linspace(1, 0.3, len(eng2) - int(1.2 * SR))]); fx.add(eng2, 32.65, 0.05, pan=0.05)
fx.add(chain_rattle(0.5, 1.0, 80), 33.95, 0.03, pan=0.05)
fx.add(thunk(1.0, 70), RAMP + 0.03, 0.09); fx.add(splash(1.0, 0.8), RAMP + 0.04, 0.07)
for k in range(6):
    row = k // 2; st = 34.3 + row * 0.45 + (k % 2) * 0.15
    for j, x in enumerate(np.arange(st + 0.19, 35.85, 0.375)):
        z = 5.0 + row * 1.25 - (x - st) * 1.6
        if z > 4: fx.add(footstep(0.6, soft=False), x, 0.012, pan=0.15 * (k % 2 * 2 - 1))
        elif z > 2.03: fx.add(clank(0.8), x, 0.014, pan=0.15 * (k % 2 * 2 - 1))
        else: fx.add(splash(0.6, 0.35, 500, 7000), x, 0.013, pan=0.15 * (k % 2 * 2 - 1))
dr = drone(5.6, 1.0); dr *= np.interp(tt(len(dr)), [0, 2.5, 4.4, 5.6], [0.15, 0.7, 1.0, 0.4]); fx.add(dr, 31.6, 0.03)
for x, p in [(33.0, -0.5), (34.9, 0.6), (35.6, -0.3)]: fx.add(far_boom(1.0), x, 0.035, pan=p)
# 11. Huelva: a church bell across the town, at the end card
for k in range(3): fx.add(church_bell(hz('A3'), 1.0, 4.0), 40.55 + k * 1.15, 0.022, pan=0.35)
# overlay graphics
EV = json.load(open('events.json'))
for e in EV:
    k, at = e['kind'], e['t']
    if k == 'title': fx.add(paper(0.6, 0.35), at, 0.012, pan=0.1)
    elif k == 'hdr': fx.add(whoosh(0.35, 0.8), at - 0.18, 0.012)
    elif k == 'roll': fx.add(whoosh(e['dur'] + 0.3, 1.0), at - 0.1, 0.015)
    elif k == 'tick': fx.add(rim(0.25 if e.get('soft') else 0.5, 1.6), at, 0.01 if e.get('soft') else 0.018, pan=-0.4)
    elif k == 'chip': fx.add(paper(0.6, 0.25), at, 0.01)
    elif k == 'card': fx.add(paper(0.7, 0.3), at, 0.012)
    elif k == 'pin': fx.add(click(0.6, 0.015, 1500, 7000), at, 0.014); fx.add(bell(hz('A6'), 0.8, 0.5), at + 0.3, 0.007)
    elif k == 'end': fx.add(paper(0.7, 0.4), at - 0.1, 0.016)
fx.y = reverb(fx.y, 1.0, 0.1, seed=7)

# ================= AMBIENCE (per scene, crossfaded at the cuts) =================
amb = np.zeros((2, N)); t_all = tt(N); F = 0.3
def span_env(a, b, v=1.0):
    p = [(a, v)] if a <= 0 else [(a, 0), (a + F, v)]
    p += [(b, v), (b + F, 0)] if b < DUR else [(DUR, v)]
    return env_pts(p)
def bed(x_st, spans, gain): amb[:] += x_st * sum(span_env(*sp) for sp in spans) * gain
room = np.stack([norm(filt(nz(N), 40, 420)), norm(filt(nz(N), 40, 420))])
bed(room, [(0, 4.45, 1.0), (6.95, 18.65, 1.0), (18.65, 22.4, 0.9), (25.2, 27.85, 0.8), (27.85, 32.65, 0.9)], 0.02)
traffic = np.stack([norm(filt(nz(N), 50, 900)), norm(filt(nz(N), 50, 900))]) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.13 * t_all))
bed(traffic, [(0, 4.45, 0.25), (4.45, 6.95, 1.0), (6.95, 18.65, 0.2)], 0.035)
clock = np.zeros((2, N))
for x in np.arange(0.2, DUR, 1.0):
    c = tick(0.5 if int(x) % 2 else 0.4); i = int(x * SR); clock[:, i:i + len(c)] += pan_st(filt(c, 600, 6000), 0.45)
bed(clock, [(0, 4.45, 1.0), (6.95, 18.65, 1.0), (25.2, 27.85, 0.6)], 0.012)
sea = np.stack([waves(DUR, 1.0, 5.2, 5, 1800), waves(DUR, 1.0, 5.6, 6, 1800, 0.4)])
bed(sea, [(22.4, 25.2, 0.7), (32.65, 35.85, 1.2)], 0.03)
wind = np.stack([norm(filt(nz(N), 120, 2000)), norm(filt(nz(N), 120, 2000))]) * (0.65 + 0.35 * np.sin(2 * np.pi * 0.19 * t_all) * np.sin(2 * np.pi * 0.06 * t_all + 1))
bed(wind, [(22.4, 25.2, 0.8), (32.65, 35.85, 1.0), (35.85, DUR, 0.6)], 0.02)
night = np.stack([crickets(DUR, 1.0, 4, 4300), crickets(DUR, 1.0, 5, 4700)])
bed(night, [(25.2, 27.85, 1.0)], 0.006)
birds = np.zeros((2, N))
for k, x in enumerate(np.arange(36.0, DUR - 1.2, 1.4)):
    l = lark(1.0, 1.1, 90 + k); i = int(x * SR); birds[:, i:i + len(l)] += pan_st(l, -0.5 if k % 2 else 0.45)
bed(birds, [(35.85, DUR, 1.0)], 0.008)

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

# ================= THE SILVERTOWN EXPLOSION: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is an original piece in D minor (70 bpm): a still, uneasy night; a tense pulse while the street looks up;
# a working ostinato for the plant in 1915; a driving string ostinato and riser into the blast, then silence and ringing
# ears; a sombre piano theme for the morning after; a semitone 'warning' horn over a ticking pulse; and a resolved ending.
# Sound effects are timed from the same numbers the picture uses (walking and running speeds, the stirring paddles,
# the blast times, the collapsing house fronts, the shattering window) and from the overlay's event list (events.json).
STRIDE = lambda k: 2 * 0.74 * np.sin(0.48 * k)
BEAT = 60 / 70
TB1, TB2, TW = 1.94, 18.5, 22.34      # the blast seen from Fort Street, the blast at the gate, the parlour window

# ---------------- extra SFX ----------------
def tick(vel=1.0):
    n = int(0.03 * SR); t = tt(n); x = np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 260) + 0.4 * filt(nz(n), 3000, 9000) * np.exp(-t * 400)
    return vel * norm(x)
def blast(vel=1.0, dur=7.0, seed=1, crack=1.0, sub=1.0):
    """a big explosion: a sharp broadband crack, a sub-bass punch that sags in pitch, and a long uneven rumble"""
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    cr = filt(r.standard_normal(n), 300, 12000) * np.exp(-t * 22) + 0.6 * filt(r.standard_normal(n), 2000, 9000) * np.exp(-t * 60)
    f = 26 + 60 * np.exp(-t * 4.0); pu = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.3)
    rum = filt(r.standard_normal(n), 20, 180) * np.exp(-t * 0.55) * (0.65 + 0.35 * np.abs(np.sin(2 * np.pi * 0.9 * t + 0.4)))
    mid = filt(r.standard_normal(n), 150, 1200) * np.exp(-t * 1.8)
    x = crack * 0.7 * norm(cr) + sub * norm(pu) + 0.9 * norm(rum) + 0.45 * norm(mid)
    return vel * norm(x) * np.minimum(1, t / 0.002)
def glass(vel=1.0, dur=1.6, seed=3, n_bits=70, crash=1.0):
    """window glass bursting: a bright crash and many small pieces tinkling down"""
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    x = crash * filt(r.standard_normal(n), 2500, 12000) * np.exp(-t * 14)
    for _ in range(n_bits):
        at = r.uniform(0, dur * 0.8) ** 1.6 / (dur * 0.8) ** 0.6; m = int(r.uniform(0.03, 0.12) * SR); tm = tt(m); f0 = r.uniform(2600, 7500)
        b = (np.sin(2 * np.pi * f0 * tm) + 0.5 * np.sin(2 * np.pi * f0 * 2.76 * tm)) * np.exp(-tm * r.uniform(40, 90))
        i = int(at * SR)
        if i + m < n: x[i:i + m] += b * r.uniform(0.15, 0.6)
    return vel * norm(filt(x, 1500, 14000)) * np.minimum(1, t / 0.002)
def rubble(dur, vel=1.0, seed=5, rate=26, low=1.0):
    """bricks and timber coming down: heavy thuds and gritty crunches"""
    r = np.random.default_rng(seed); n = int(dur * SR); x = 0.25 * filt(r.standard_normal(n), 200, 3000) * np.exp(-tt(n) * 1.2)
    for _ in range(int(rate * dur)):
        at = r.uniform(0, dur) ** 1.5 / dur ** 0.5; m = int(r.uniform(0.06, 0.2) * SR); tm = tt(m); i = int(at * SR)
        th = low * np.sin(2 * np.pi * np.cumsum(r.uniform(55, 140) * (1 + 0.6 * np.exp(-tm * 40))) / SR) * np.exp(-tm * 30) + 0.6 * filt(r.standard_normal(m), 400, 5000) * np.exp(-tm * 45)
        if i + m < n: x[i:i + m] += th * r.uniform(0.3, 1)
    return vel * norm(x)
def patter(dur, vel=1.0, seed=7, rate=40):   # small debris raining down on roofs and setts
    r = np.random.default_rng(seed); n = int(dur * SR); x = np.zeros(n)
    for _ in range(int(rate * dur)):
        at = r.uniform(0, dur); m = int(0.03 * SR); i = int(at * SR)
        if i + m < n: x[i:i + m] += filt(r.standard_normal(m), 600, 6000) * np.exp(-tt(m) * 120) * r.uniform(0.2, 1)
    return vel * norm(x) * np.minimum(1, tt(n) / 0.2) * np.minimum(1, (dur - tt(n)) / 0.6)
def roar(dur, vel=1.0, seed=9, lo=40, hi=900):  # a big fire's roar
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    x = filt(r.standard_normal(n), lo, hi) * (0.7 + 0.3 * filt(np.abs(r.standard_normal(n)), None, 3, 1) / 0.8)
    return vel * norm(x)
def whump(vel=1.0, dur=1.2):  # flammable vapour catching: a soft low 'whoomp'
    n = int(dur * SR); t = tt(n); f = 60 + 90 * np.exp(-t * 8)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) + 0.6 * filt(nz(n), 100, 1500) * np.sin(np.pi * np.minimum(1, t / 0.5)) * np.exp(-t * 3)
    return vel * norm(x) * np.minimum(1, t / 0.03)
def hose(dur, vel=1.0, seed=11):  # a hose jet: a steady hiss with a pulse from the pump
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    x = filt(r.standard_normal(n), 900, 7000) * (0.85 + 0.15 * np.sin(2 * np.pi * 7.5 * t))
    return vel * norm(x) * seg(n, 0.2, 0.3)
def pump(dur, vel=1.0, rate=7.5):  # the fire engine's petrol pump: a low chugging
    n = int(dur * SR); t = tt(n); x = np.zeros(n); g = np.exp(-tt(int(0.08 * SR)) * 40)
    for at in np.arange(0, dur - 0.1, 1 / rate):
        i = int(at * SR); m = len(g); x[i:i + m] += g * np.sin(2 * np.pi * 52 * tt(m)) * (1 if int(at * rate) % 2 else 0.7)
    x += 0.3 * filt(nz(n), 60, 400)
    return vel * norm(x) * seg(n, 0.2, 0.3)
def stir(dur, vel=1.0, w=1.6, ph=0.0, seed=13):  # a paddle working thick molten TNT: a slow, heavy swish
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    x = filt(r.standard_normal(n), 250, 2200) * (0.25 + 0.75 * (0.5 + 0.5 * np.cos(2 * (w * t + ph))) ** 2)
    x += 0.4 * filt(r.standard_normal(n), 60, 300) * (0.5 + 0.5 * np.cos(2 * (w * t + ph)))
    return vel * norm(x) * seg(n, 0.2, 0.2)
def clink(vel=1.0, f=2650):  # teacup on saucer
    n = int(0.35 * SR); t = tt(n); x = np.sin(2 * np.pi * f * t) * np.exp(-t * 26) + 0.5 * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t * 40)
    return vel * norm(x) * np.minimum(1, t / 0.001)
def ring(dur, vel=1.0, f=3900):  # ringing ears after the blast
    n = int(dur * SR); t = tt(n); x = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 1.004 * t)
    return vel * x * np.minimum(1, t / 0.3) * np.exp(-t * 1.2)
def gasflame(dur, vel=1.0, seed=15):  # a gas street lamp's faint hiss
    r = np.random.default_rng(seed); n = int(dur * SR); return vel * norm(filt(r.standard_normal(n), 2500, 8000)) * seg(n, 0.1, 0.2)
def flap_cloth(vel=1.0, dur=0.6):  # curtains blown in
    n = int(dur * SR); t = tt(n); x = filt(nz(n), 200, 2500) * np.sin(np.pi * t / dur) * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * t))
    return vel * norm(x)

fx = Bus()
def steps(times, vel, pan=0.0, hard=True, jit=0.15):
    for i, at in enumerate(times): fx.add(footstep(vel * (1 - jit + jit * 2 * rng.random()), soft=not hard), at, 1.0, pan=pan)

# ---- 1. hook: a man walks home; the flash; the shock arrives; slates and glass come down ----
steps([(0.26 + 0.521 * j) / 1.15 for j in range(5)], 0.028, pan=-0.35)
fx.add(blast(1.0, 7.5, seed=1, crack=0.7), TB1 + 0.06, 0.15)                    # 88 m away: the crack and the punch
fx.add(boom(4.0, 1.0, 64, 24), TB1 + 0.14, 0.09)                                   # the shock wave arriving as the camera shakes
fx.add(glass(1.0, 1.8, seed=21, n_bits=90), 2.18, 0.06, pan=0.4); fx.add(glass(1.0, 1.6, seed=22, n_bits=70), 2.3, 0.05, pan=-0.45)
fx.add(patter(2.2, 1.0, seed=23, rate=55), 2.2, 0.05, pan=0.1)
fx.add(rubble(1.6, 1.0, seed=24, rate=14), 2.35, 0.05, pan=-0.2)
# ---- 2. the street looks up: a fire roaring beyond the roofs ----
# ---- 3. the reveal: the burning ruins ----
# ---- 4. the floor in 1915: paddles, steam, a man carrying a crate ----
for i, ph in enumerate([0.0, 1.3, 2.6]): fx.add(stir(2.7, 1.0, 1.6, ph, seed=30 + i), 11.25, 0.03, pan=[-0.5, 0.0, 0.5][i])
for i, ph in enumerate([0.6, 1.9, 3.1]): fx.add(stir(2.5, 1.0, 1.6, ph, seed=40 + i), 35.8, 0.03, pan=[0.5, 0.0, -0.5][i])
steps([11.25 + (0.2125 + 0.425 * j) / 1.05 for j in range(int(10.7 / 0.425)) if 11.25 + (0.2125 + 0.425 * j) / 1.05 < 13.85], 0.03, pan=0.2, hard=False)
steps([35.8 + (0.2125 + 0.425 * j) / 1.0 for j in range(30) if 35.8 + (0.2125 + 0.425 * j) / 1.0 < 38.2], 0.028, pan=-0.2, hard=False)
fx.add(hiss(2.6, 1.0), 11.25, 0.006, pan=0.3); fx.add(hiss(2.4, 1.0), 35.8, 0.006, pan=-0.3)
# ---- 5. the fire in the melt-pot room ----
fx.add(whump(1.0, 1.4), 14.28, 0.12)
for t0, dist in [(14.5, 10.9), (14.62, 15.4), (14.7, 6.2)]:
    steps([t0 + (0.6 + 1.25 * j) / 3.3 for j in range(int(dist / 1.25)) if t0 + (0.6 + 1.25 * j) / 3.3 < 16.55], 0.04, pan=rng.uniform(-0.3, 0.3), hard=False)
# ---- 6. outside: hose, pump; the blast at the gate ----
fx.add(hose(1.98, 1.0), 16.55, 0.03, pan=0.15); fx.add(pump(1.98, 1.0), 16.55, 0.035, pan=-0.3)
fx.add(blast(1.0, 9.0, seed=2, crack=1.0), TB2, 0.3)
fx.add(boom(5.0, 1.0, 70, 22), TB2 + 0.04, 0.16)
fx.add(glass(1.0, 2.0, seed=25, n_bits=110), TB2 + 0.12, 0.08, pan=-0.3); fx.add(glass(1.0, 2.0, seed=26, n_bits=110), TB2 + 0.2, 0.08, pan=0.35)
fx.add(rubble(2.4, 1.0, seed=27, rate=22), TB2 + 0.35, 0.07); fx.add(patter(2.6, 1.0, seed=28, rate=70), TB2 + 0.5, 0.08)
fx.add(ring(2.2, 1.0), TB2 + 0.25, 0.004, pan=0.0)
# ---- 7. the houses on the road: windows burst, fronts fall in, roofs fly ----
for hi in range(4):
    tb = 20.18 + 0.07 * hi
    fx.add(glass(1.0, 1.2, seed=50 + hi, n_bits=40), tb, 0.03, pan=-0.4 + 0.25 * hi)
    fx.add(rubble(1.4, 1.0, seed=60 + hi, rate=18), tb + 0.75, 0.045, pan=-0.4 + 0.25 * hi)
fx.add(boom(2.5, 0.8, 55, 30), 20.18, 0.06); fx.add(patter(1.8, 1.0, seed=29, rate=50), 20.4, 0.03)
# ---- 8. the parlour: tea, then the window blows in ----
fx.add(clink(0.7), 22.24, 0.03, pan=0.2)
fx.add(boom(1.6, 1.0, 80, 35), TW, 0.08); fx.add(glass(1.0, 1.1, seed=31, n_bits=120, crash=1.4), TW + 0.01, 0.09)
fx.add(flap_cloth(1.0, 0.6), TW + 0.03, 0.04, pan=-0.2)
for i in range(3): fx.add(clink(0.5, 2400 + 300 * i), TW + 0.06 + 0.05 * i, 0.02, pan=0.3 - 0.3 * i)
# ---- 9. the map: the shock rolls across London; the Greenwich gasholder goes up ----
for i in range(4): fx.add(boom(2.2, 0.6, 45, 26), 23.4 + i * 0.28, 0.05 * (1 - 0.2 * i)); fx.add(whoosh(0.9, 0.5), 23.35 + i * 0.28, 0.012)
fx.add(blast(0.6, 3.5, seed=4, crack=0.3, sub=0.6), 24.0, 0.09, pan=-0.3)
# ---- 10. the morning after: bearers' steps, a hose on the ruins ----
steps([25.72 + 4.34 * k for k in np.linspace(0.02, 0.98, 27)], 0.022, pan=-0.1, hard=False)
fx.add(hose(4.34, 1.0), 25.72, 0.012, pan=-0.3); fx.add(pump(4.34, 0.8), 25.72, 0.008, pan=-0.5)
# ---- overlay events ----
EV = json.load(open('events.json'))
for e in EV:
    k, at = e['kind'], e['t']
    if k == 'title': fx.add(boom(2.2, 0.7, 50, 30), at, 0.05)
    elif k == 'hdr': fx.add(whoosh(0.35, 0.8), at - 0.18, 0.006)
    elif k == 'tick': fx.add(tick(0.4 if e.get('soft') else 0.7), at, 0.005 if e.get('soft') else 0.009, pan=-0.4)
    elif k in ('chip', 'card'): fx.add(paper(0.6, 0.25), at, 0.006)
    elif k == 'big': fx.add(whoosh(0.3, 0.8), at - 0.15, 0.012)
    elif k == 'end': fx.add(paper(0.7, 0.4), at - 0.1, 0.01)
fx.y = reverb(fx.y, 1.4, 0.14, seed=7)
fx.y *= env_pts([(0, 1), (18.45, 1), (18.52, 0.4), (18.95, 0.4), (19.3, 1), (DUR, 1)])     # the word 'exploded' stays clear; the rumble swells in the pause after it

# ================= MUSIC =================
music = np.zeros((2, N))
def put(x, at, gain=1.0, pan=0.0):
    i = int(round(at * SR)); st = pan_st(x, pan) if x.ndim == 1 else x
    if i < 0: st = st[:, -i:]; i = 0
    L = min(st.shape[1], N - i)
    if L > 0: music[:, i:i + L] += gain * st[:, :L]
CH = {'Dm': ['D3', 'A3', 'D4', 'F4'], 'Bb': ['Bb2', 'F3', 'Bb3', 'D4'], 'Gm': ['G2', 'D3', 'G3', 'Bb3'], 'A': ['A2', 'E3', 'A3', 'C#4'],
      'Asus': ['A2', 'E3', 'A3', 'D4'], 'F': ['F2', 'C3', 'F3', 'A3'], 'C': ['C3', 'G3', 'C4', 'E4'], 'Dm/F': ['F2', 'A3', 'D4', 'F4'],
      'Gm/Bb': ['Bb2', 'D3', 'G3', 'Bb3'], 'Eb': ['Eb3', 'Bb3', 'Eb4', 'G4'], 'D': ['D3', 'A3', 'D4', 'F#4'], 'Dsus': ['D3', 'A3', 'D4', 'G4']}
ROOT = {k: v[0] for k, v in CH.items()}
def up(n, o=1): return n[:-1] + str(int(n[-1]) + o)
def chords(seq, t0, L, vel=0.5, kind='strings', bright=1500, att=0.5, bass=0.55):
    for k, c in enumerate(seq):
        at = t0 + k * L
        if kind == 'strings': put(strings(CH[c], L + 0.6, vel, att, 0.8, bright), at)
        else: put(pad(CH[c], L + 0.8, vel, att, 1.0), at)
        if bass: put(strings([up(ROOT[c], -1)], L + 0.6, vel * bass, att, 0.8, 500), at)
def ostinato(seq, t0, L, vel=0.2, step=BEAT / 4, inst='str', t_end=None, crescendo=0.0):
    for k, c in enumerate(seq):
        notes = CH[c]; m = int(round(L / step))
        for j in range(m):
            at = t0 + k * L + j * step
            if t_end and at >= t_end: return
            v = vel * (1 + crescendo * (at - t0) / max(1e-3, (t_end or t0 + len(seq) * L) - t0)) * (1.15 if j % 4 == 0 else 0.85)
            f = hz(notes[[0, 2, 1, 2][j % 4]])
            s = pizz(f, v) if inst == 'pizz' else strings([f], step * 1.1, v, 0.01, 0.05, 2200, 0.0)
            put(s, at, 1.0, pan=0.3 * np.sin(j * 1.3))
def melody(notes, t0, vel=0.32, inst='piano', pan=-0.1):   # [(beat offset, note, beats), ...]
    for b, nm, d in notes:
        f = hz(nm)
        s = piano(f, max(1.2, d * BEAT + 0.9), vel) if inst == 'piano' else horn(f, d * BEAT + 0.3, vel) if inst == 'horn' else celesta(f, 1.8, vel) if inst == 'celesta' else strings([nm], d * BEAT + 0.4, vel, 0.2, 0.5, 2600)
        put(s, t0 + b * BEAT, 1.0, pan=pan)
L2 = 2 * BEAT; L4 = 4 * BEAT
# the sombre theme (aftermath, and resolved at the end)
THEME = [(0, 'A4', 1.5), (1.5, 'F4', 0.5), (2, 'E4', 1), (3, 'D4', 1), (4, 'E4', 1), (5, 'F4', 1), (6, 'G4', 2), (8, 'F4', 1.5), (9.5, 'E4', 0.5), (10, 'D4', 1), (11, 'C#4', 1), (12, 'D4', 3)]

# A. 0 - 1.94: a still night: a low drone, two high piano notes, an uneasy cello note
put(pad(['D2', 'A2'], 2.3, 0.35, 0.6, 0.3), 0.0, 0.8)
put(piano(hz('A5'), 2.0, 0.22), 0.25, 1.0, pan=0.3); put(piano(hz('F5'), 2.0, 0.2), 1.1, 1.0, pan=0.25)
put(strings(['Eb3'], 1.6, 0.14, 0.5, 0.25, 700), 0.4, 1.0)
# B. 2.4 - 4.0: after the blast and the title: a deep swell
put(brass(['D2', 'A2', 'D3'], 1.8, 0.45, 0.25, 0.9, 1100), 2.35, 1.0); put(strings(CH['Dm'], 2.2, 0.35, 0.4, 0.9, 1000), 2.4, 1.0)
put(timp(hz('D2'), 0.6), 2.4, 1.0)
# C. 4.0 - 6.66: the street looks up: a heartbeat pulse and tremolo strings
for c, at in [('Dm', 4.0), ('Bb', 5.33)]: put(strings(CH[c], 1.6, 0.3, 0.3, 0.5, 1300, 0.012), at, 1.0); put(strings([up(ROOT[c], -1)], 1.6, 0.2, 0.3, 0.5, 500), at, 1.0)
for at in np.arange(4.05, 6.6, BEAT): put(timp(hz('D2'), 0.32, 0.9), at, 1.0); put(timp(hz('D2'), 0.18, 0.7), at + 0.22, 1.0)
put(strings(['A5', 'Bb5'], 2.6, 0.06, 1.2, 0.6, 4000), 4.0, 1.0, pan=0.3)
# D. 6.66 - 9.92: 'but it wasn't an air raid': the pulse stops; the strings descend; a hit on 'factory'
put(strings(['D3', 'G3', 'A3', 'D4'], 1.3, 0.3, 0.2, 0.6, 1200), 6.66, 1.0)
for i, c in enumerate(['Gm', 'Eb', 'Asus']): put(strings(CH[c], 0.95, 0.3, 0.2, 0.4, 1100), 7.8 + i * 0.32, 0.9)
put(brass(['D2', 'A2', 'D3', 'F3'], 1.4, 0.5, 0.04, 0.9, 1600), 8.76, 1.0); put(timp(hz('D2'), 0.8), 8.76, 1.0); put(strings(CH['Dm'], 1.4, 0.35, 0.05, 0.9, 1500), 8.76, 1.0)
# E. 9.92 - 13.85: 1915: the plant at work: a pizzicato ostinato, a clock-like woodblock, a celesta figure
chords(['Dm', 'Bb', 'F', 'A'], 9.92, (13.85 - 9.92) / 4, 0.18, 'pad', att=0.4, bass=0.4)
ostinato(['Dm', 'Bb', 'F', 'A'], 9.92, (13.85 - 9.92) / 4, 0.2, BEAT / 2, 'pizz')
for at in np.arange(9.92, 13.8, BEAT): put(woodblock(0.35, 1100), at, 0.5, pan=-0.3)
melody([(0, 'D6', 1), (1, 'F6', 1), (2, 'E6', 1), (3, 'A5', 1)], 10.4, 0.16, 'celesta', pan=0.3)
# F. 13.85 - 18.5: the fire: a driving string ostinato, swelling brass, toms, a riser into the blast; then silence
seq = ['Dm', 'Bb', 'Gm', 'A', 'Dm', 'Bb', 'Gm', 'A']
chords(seq, 13.85, (18.5 - 13.85) / 8, 0.32, 'strings', 1400, 0.2)
ostinato(seq, 13.85, (18.5 - 13.85) / 8, 0.12, BEAT / 4, 'str', t_end=18.45, crescendo=1.2)
for j in range(int((18.45 - 14.3) / (BEAT / 2))):
    at = 14.3 + j * BEAT / 2; put(tom(0.18 + 0.2 * j / 12, 80 if j % 2 else 64, 0.4), at, 1.0, pan=0.25 * (-1) ** j)
put(brass(['D3', 'A3', 'D4'], 2.0, 0.3, 0.8, 0.3, 1800), 16.5, 1.0); put(brass(['Bb2', 'F3', 'Bb3', 'D4'], 1.6, 0.4, 0.6, 0.1, 2200), 17.0, 1.0)
put(riser(2.0, 0.45, 300, 7000), 16.5, 1.0); put(rev_cymbal(1.2, 0.5), 17.3, 1.0); put(troll(hz('A2'), 1.9, 0.1, 1.0), 16.6, 0.35)
# G-H. 18.5 - 23.3: no music at the blast; then a low, ominous cluster under the collapse
put(pad(['D2', 'A2', 'Eb3'], 3.6, 0.35, 1.2, 1.0), 19.7, 0.8); put(strings(['D2', 'A2'], 3.4, 0.25, 1.0, 1.0, 500), 19.9, 1.0)
# I. 23.3 - 25.72: the map: rising strings and a low horn as the shock spreads
put(strings(['D3', 'A3', 'D4', 'E4'], 2.5, 0.3, 0.8, 0.6, 1800), 23.3, 1.0); put(horn(hz('D3'), 2.2, 0.32), 23.45, 1.0); put(horn(hz('A3'), 1.6, 0.25), 24.2, 1.0)
put(swell_cym(2.0, 0.25), 23.6, 1.0)
# J. 25.72 - 32.6: the morning after: the sombre theme on piano over strings
seq = ['Dm', 'Bb', 'Gm', 'A', 'Dm', 'Bb', 'F', 'A']
chords(seq, 25.72, (32.6 - 25.72) / 8, 0.22, 'strings', 1200, 0.6, bass=0.5)
melody(THEME, 25.9, 0.3, 'piano')
# K. 32.6 - 38.22: the warning: a ticking pulse, a semitone horn figure, rising
chords(['Dm', 'Dm', 'Bb', 'A'], 32.6, (38.22 - 32.6) / 4, 0.2, 'pad', att=0.6, bass=0.6)
for j, at in enumerate(np.arange(32.65, 38.15, BEAT / 2)): put(pizz(hz('D3') if j % 2 == 0 else hz('A2'), 0.25 + 0.15 * (at - 32.6) / 5.6), at, 1.0, pan=0.2 * (-1) ** j)
for at in np.arange(32.65, 38.15, BEAT): put(woodblock(0.3, 1300), at, 0.45, pan=-0.35)
for at, a, b in [(33.0, 'D4', 'Eb4'), (34.7, 'D4', 'Eb4'), (36.4, 'F4', 'Gb4')]: put(horn(hz(a), 0.8, 0.28), at, 1.0); put(horn(hz(b), 0.9, 0.3), at + 0.6, 1.0)
put(riser(1.6, 0.25, 300, 4000), 36.6, 1.0); put(troll(hz('A2'), 1.4, 0.1, 0.7), 36.8, 0.3)
# L. 38.22 - 47.0: the name, a hit on 'Explosion', then the theme resolves to D major
chords(['Dm', 'Bb'], 38.22, 0.86, 0.3, 'strings', 1600, 0.3)
put(brass(['D2', 'A2', 'D3', 'F3'], 2.5, 0.55, 0.03, 1.6, 1800), 39.94, 1.0); put(timp(hz('D2'), 0.9), 39.94, 1.0); put(cymbal(0.35, 3.0), 39.94, 1.0)
seq = ['Bb', 'F', 'Gm', 'Asus', 'A']
for k, (c, L) in enumerate(zip(seq, [1.4, 1.4, 1.4, 0.9, 0.9])):
    at = 40.4 + sum([1.4, 1.4, 1.4, 0.9, 0.9][:k]); put(strings(CH[c], L + 0.6, 0.3, 0.4, 0.7, 1500), at); put(strings([up(ROOT[c], -1)], L + 0.6, 0.18, 0.4, 0.7, 500), at)
melody([(0, 'F5', 1.5), (1.5, 'E5', 0.5), (2, 'D5', 1.5), (3.5, 'C5', 0.5), (4, 'D5', 2), (6, 'E5', 2)], 40.4, 0.26, 'piano')
put(strings(CH['D'] + ['A4'], 4.6, 0.3, 1.0, 3.2, 1400), 46.0 - 4.6 + 0.6, 1.0); put(strings(['D2'], 4.6, 0.2, 1.0, 3.2, 400), 46.0 - 4.6 + 0.6, 1.0)
put(piano(hz('D5'), 3.5, 0.22), 42.0, 1.0, pan=0.15); put(piano(hz('F#5'), 3.0, 0.18), 42.6, 1.0, pan=0.2); put(piano(hz('A5'), 3.0, 0.16), 43.2, 1.0, pan=0.25)
music = reverb(music, 2.6, 0.3, seed=11)
music[:, int(TB2 * SR):int((TB2 + 1.2) * SR)] *= np.linspace(0, 1, int(1.2 * SR)) ** 3     # the blast takes over: the music is knocked out

# ================= AMBIENCE (per scene, crossfaded at the cuts) =================
amb = np.zeros((2, N)); t_all = tt(N); F = 0.25
def span_env(a, b, v=1.0):
    p = [(a, v)] if a <= 0 else [(a, 0), (a + F, v)]
    p += [(b, v), (b + F, 0)] if b < DUR else [(DUR, v)]
    return env_pts(p)
def bed(x_st, spans, gain): amb[:] += x_st * sum(span_env(a, b, 1.0) * v for a, b, v in spans) * gain
def st2(f): return np.stack([norm(f(0)), norm(f(1))])
town = st2(lambda s: filt(nz(N), 50, 500)) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.07 * t_all))
bed(town, [(0, 1.94, 1.0), (9.92, 11.25, 0.8), (32.6, 35.8, 0.8)], 0.02)
lamp = np.stack([gasflame(DUR, 1.0, 15), gasflame(DUR, 1.0, 16)])
bed(lamp, [(0, 2.16, 1.0)], 0.004)
fire = np.stack([roar(DUR, 1.0, 9), roar(DUR, 1.0, 10)]); crk = np.stack([crackle(DUR, 1.0, 26, 12), crackle(DUR, 1.0, 26, 13)])
bed(fire, [(2.3, 4.0, 0.6), (4.0, 6.66, 0.7), (6.66, 9.92, 1.2), (14.3, 16.55, 0.7), (16.55, 18.5, 1.3), (18.6, 20.0, 1.0), (20.0, 22.2, 1.1), (25.72, 30.06, 0.25), (38.22, 43.0, 0.2)], 0.03)
bed(crk, [(2.6, 4.0, 0.5), (4.0, 6.66, 0.5), (6.66, 9.92, 1.2), (14.3, 16.55, 1.0), (16.55, 18.5, 0.8), (20.0, 22.2, 0.6), (25.72, 30.06, 0.45), (30.06, 32.6, 0.25), (38.22, 47.0, 0.25)], 0.012)
crowd = np.stack([murmur(DUR, 1.0, 3, 6), murmur(DUR, 1.0, 4, 6)])
bed(crowd, [(4.0, 6.66, 1.0), (25.72, 30.06, 0.35)], 0.007)
hall = st2(lambda s: filt(nz(N), 40, 260)) * (0.85 + 0.15 * np.sin(2 * np.pi * 1.6 * t_all))     # the works: a deep machinery hum
bed(hall, [(11.25, 13.85, 1.0), (13.85, 16.55, 0.6), (35.8, 38.22, 1.0)], 0.03)
birds = np.zeros(N)
for at in np.arange(10.0, 11.0, 0.6): b = gull(0.8, 0.45); i = int(at * SR); birds[i:i + len(b)] += b * 0.5
for at in np.arange(26.0, 31.5, 1.9): b = lark(1.0, 0.7, int(at * 10)); i = int(at * SR); birds[i:i + len(b)] += b * 0.25
for at in [33.2, 34.9]: b = gull(0.7, 0.4); i = int(at * SR); birds[i:i + len(b)] += b * 0.4
amb += pan_st(birds, 0.3) * 0.006
room = st2(lambda s: filt(nz(N), 80, 600))
bed(room, [(22.2, 23.3, 1.0)], 0.008)
clock = np.zeros(N)
for at in np.arange(22.2, 23.3, 0.5): b = tick(0.5); i = int(at * SR); clock[i:i + len(b)] += b
amb += pan_st(clock, -0.5) * 0.006
wind = st2(lambda s: filt(nz(N), 120, 1400)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t_all))
bed(wind, [(25.72, 32.6, 0.8), (38.22, 47.0, 1.0)], 0.012)
sub = st2(lambda s: filt(nz(N), 20, 90))
bed(sub, [(18.6, 20.0, 1.0), (20.0, 22.2, 0.6)], 0.04)

# ================= MIX =================
voice = load('narration.mp3')[:N]; voice = np.pad(voice, (0, N - len(voice)))
hop = 441; fr = N // hop; rms = np.sqrt((voice[:fr * hop].reshape(fr, hop) ** 2).mean(1))
act = np.clip((20 * np.log10(rms + 1e-6) + 42) / 14, 0, 1); env = np.zeros(fr); y = 0
for i, a in enumerate(act): y += (0.5 if a > y else 0.035) * (a - y); env[i] = y
duckv = np.interp(np.arange(N), np.arange(fr) * hop, env)
def level(x):
    m = x if x.ndim == 1 else x.mean(0); a = np.abs(m); return 20 * np.log10(np.sqrt((m[a > 1e-4] ** 2).mean()) + 1e-9)
v_db = level(voice); m_db = level(music)
music_g = 10 ** ((v_db - 13 - m_db) / 20)        # music ~13 dB under the voice in the gaps, ~17 dB under while he speaks
fx.y *= 2.5; amb *= 2.0
mix = np.stack([voice, voice]) * 0.95 + music * music_g * (1 - 0.38 * duckv) + fx.y * (1 - 0.45 * duckv) + amb * (1 - 0.25 * duckv)
fo = int(1.2 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
sc = 0.89 / pk
np.savez('stems.npz', music=(music * music_g * (1 - 0.38 * duckv) * sc).astype(np.float32), fx=(fx.y * (1 - 0.45 * duckv) * sc).astype(np.float32), amb=(amb * sc).astype(np.float32), voice=(voice * 0.95 * sc).astype(np.float32))
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')

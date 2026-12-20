# ================= THE GREAT MOLASSES FLOOD (Boston, 15 January 1919): score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is an original piece in D minor at 84 bpm: an uneasy heartbeat and a high string tremolo under the hook; a
# low, wide string chord and a lonely piano motif over Boston; a calm, slightly too-sweet celesta tune with pizzicato for
# lunchtime on Commercial Street that turns sour under the tank; silence for the rivets; a full hit on 'burst'; a driving
# string ostinato with brass, timpani and cymbal swells for the wave; a drop to slow strings and piano for the trapped
# people, the horses and the rescue; a low brass sting for 'even worse'; a ticking pizzicato-and-celesta mystery for the
# flashback that grows dissonant on 'not properly addressed'; warm piano and strings for the cleanup; and a broad string
# and horn statement of the piano motif under the title, settling on D.
# Sound effects follow the numbers the picture uses (the walker's 1.35 m/s and the run, the horse's gait, the El train's
# position, the rivet times from the scene's hash, the moments the wave reaches the house, the fire station and the El,
# the drips' fall cycle, the brushes, the shovels) and the overlay's event list (events.json).
BEAT = 60 / 84
def hsh(i, k=0):
    h = np.sin(i * 127.1 + k * 311.7 + 0.5) * 43758.5453; return h - np.floor(h)
def tauHit(d): return -2.8 * np.log(1 - (d - 13.7) / 48)

# ---------------- SFX for this short ----------------
def tick(vel=1.0):
    n = int(0.03 * SR); t = tt(n); x = np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 260) + 0.4 * filt(nz(n), 3000, 9000) * np.exp(-t * 400)
    return vel * norm(x)
def rivet(vel=1.0, seed=0):   # a rivet head shearing off: a hard crack, a short metallic ring, a thump
    r = np.random.default_rng(seed); n = int(0.35 * SR); t = tt(n); x = 0.9 * filt(r.standard_normal(n), 1500, 11000) * np.exp(-t * 180)
    for f, d in [(2100, 26), (3380, 34), (5150, 44), (7300, 60)]: x += 0.35 * np.sin(2 * np.pi * f * r.uniform(0.95, 1.05) * t) * np.exp(-t * d)
    x += 0.5 * np.sin(2 * np.pi * 90 * t) * np.exp(-t * 30)
    return vel * norm(x) * np.minimum(1, t / 0.0005)
def groan(dur, vel=1.0, f0=55, seed=1):   # stressed steel: a slow, wavering low tone through metallic resonances, with creaks
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); k = t / dur
    f = f0 * (1 + 0.25 * np.sin(2 * np.pi * 0.7 * t + r.uniform(0, 6)) + 0.4 * k); ph = np.cumsum(f) / SR; saw = 2 * (ph % 1) - 1
    x = filt(saw, 150, 900, 2) + 0.6 * filt(saw, 1100, 1700, 2) * (0.5 + 0.5 * np.sin(2 * np.pi * 3.1 * t))
    x += 0.3 * filt(r.standard_normal(n), 300, 2500) * (np.sin(2 * np.pi * 9 * t) > 0.6)
    return vel * norm(x) * np.sin(np.pi * k) ** 0.8
def tear(dur=1.2, vel=1.0, seed=2):   # steel plates tearing open along a seam: a screech sweeping down, crackle, a boom underneath
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); k = t / dur
    fc = 2600 * (1 - 0.6 * k); x = np.zeros(n)
    for j in range(4): x += np.sin(2 * np.pi * np.cumsum(fc * (1 + 0.07 * j) * (1 + 0.02 * np.sin(2 * np.pi * (31 + 7 * j) * t))) / SR) / (j + 1)
    x = 0.5 * x * np.exp(-t * 2.5) + 0.6 * filt(r.standard_normal(n), 800, 6000) * np.exp(-t * 3) * (0.6 + 0.4 * (r.random(n) > 0.97))
    return vel * norm(x) * np.minimum(1, t / 0.003)
def roar(dur, vel=1.0, seed=3, lp=500):   # the wave: a deep rolling rumble with a wet, churning top
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    lfo = np.interp(t, np.linspace(0, dur, max(4, int(dur * 3))), r.uniform(0.55, 1.0, max(4, int(dur * 3))))
    x = filt(np.cumsum(r.standard_normal(n)) * 0.02, 25, lp) + 0.5 * filt(r.standard_normal(n), 150, 900) * lfo + 0.18 * filt(r.standard_normal(n), 900, 3000) * lfo ** 2
    return vel * norm(x)
def crash_wood(vel=1.0, seed=4):   # timber walls giving way: a deep crack, splintering, boards falling
    r = np.random.default_rng(seed); n = int(1.6 * SR); t = tt(n); x = filt(r.standard_normal(n), 60, 600) * np.exp(-t * 3) + 0.8 * filt(r.standard_normal(n), 500, 5000) * np.exp(-t * 8)
    for j in range(14):
        i = int(r.uniform(0.02, 1.2) * SR); m = int(0.06 * SR); b = filt(r.standard_normal(m), 400, 4000) * np.exp(-tt(m) * 60); x[i:i + m] += b * r.uniform(0.3, 0.8) * np.exp(-i / SR * 1.5)
    return vel * norm(x) * np.minimum(1, t / 0.002)
def glop(vel=1.0, seed=5, dur=0.4):   # a thick, sticky slosh: a low bubble pop over a muffled splash
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); f = 160 * r.uniform(0.8, 1.2) * np.exp(-t * 4) + 55
    x = 0.8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) + filt(r.standard_normal(n), 120, 900) * np.exp(-t * 12)
    return vel * norm(x) * np.minimum(1, t / 0.004)
def squelch_step(vel=1.0, seed=6):   # a boot pulled out of molasses: a suck, then a slow pop
    r = np.random.default_rng(seed); n = int(0.5 * SR); t = tt(n); k = t / 0.5
    x = filt(r.standard_normal(n), 200, 1400) * np.sin(np.pi * np.minimum(1, k * 1.4)) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 40 * t))
    x += 0.6 * np.sin(2 * np.pi * np.cumsum(220 * np.exp(-np.maximum(0, t - 0.3) * 8) + 60) / SR) * (t > 0.3) * np.exp(-np.maximum(0, t - 0.3) * 14)
    return vel * norm(x)
def whinny(vel=1.0, dur=1.2, seed=7):   # a horse's alarmed whinny: a rising call that breaks into a trembling fall
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); k = t / dur
    f = np.where(k < 0.25, 450 + 950 * k / 0.25, 1400 - 900 * (k - 0.25) / 0.75) * (1 + 0.06 * np.sin(2 * np.pi * 17 * t) * (k > 0.25))
    ph = np.cumsum(f) / SR; src = np.maximum(0, np.sin(2 * np.pi * ph)) ** 4 + 0.15 * r.standard_normal(n)
    x = filt(src, 700, 1600, 2) + 0.8 * filt(src, 2000, 3200, 2) + 0.3 * filt(src, 3600, 5000, 2)
    return vel * norm(x) * np.sin(np.pi * k) ** 0.5 * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t))
def snort(vel=1.0, seed=8):
    r = np.random.default_rng(seed); n = int(0.4 * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 200, 2200) * np.sin(np.pi * t / 0.4) ** 2 * (1 + 0.8 * np.sin(2 * np.pi * 34 * t)))
def clop(vel=1.0, seed=9):   # a shod hoof on granite setts
    r = np.random.default_rng(seed); n = int(0.12 * SR); t = tt(n); f = r.uniform(700, 900)
    return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 70) + 0.6 * filt(r.standard_normal(n), 1500, 7000) * np.exp(-t * 120) + 0.4 * np.sin(2 * np.pi * 180 * t) * np.exp(-t * 40))
def wheels(dur, vel=1.0, seed=10):   # iron tyres rolling over setts
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 80, 900) * (0.6 + 0.4 * (r.random(n) > 0.995).astype(float).cumsum() % 2))
def el_train(dur, vel=1.0, seed=11, rate=2.6):   # an elevated train overhead: a steel rumble and the clack of rail joints
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = filt(r.standard_normal(n), 40, 400) + 0.4 * filt(r.standard_normal(n), 600, 2500)
    for at in np.arange(0.1, dur - 0.1, 1 / rate):
        for dd in (0, 0.11):
            i = int((at + dd) * SR); m = int(0.07 * SR); b = filt(r.standard_normal(m), 300, 3000) * np.exp(-tt(m) * 70) * 2.5; x[i:i + m] += b[:max(0, min(m, n - i))]
    return vel * norm(x)
def drip(vel=1.0, seed=12, f=None):   # a thick drop landing in a tin pail
    r = np.random.default_rng(seed); n = int(0.25 * SR); t = tt(n); f = f or r.uniform(900, 1400)
    return vel * norm(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.6 * np.exp(-t * 40))) / SR) * np.exp(-t * 26) + 0.3 * filt(r.standard_normal(n), 2000, 7000) * np.exp(-t * 90))
def swish(vel=1.0, seed=13, dur=0.35):   # a wide paint brush across riveted steel
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 1500, 7000) * np.sin(np.pi * t / dur) ** 1.5 * (0.7 + 0.3 * np.sin(2 * np.pi * 47 * t)))
def scrape(vel=1.0, seed=14):   # a spade pushed into sand, then a thrown spadeful landing
    r = np.random.default_rng(seed); n = int(0.9 * SR); t = tt(n); x = filt(r.standard_normal(n), 900, 6000) * np.sin(np.pi * np.minimum(1, t / 0.4)) ** 2 * (t < 0.4) * (0.6 + 0.4 * (r.random(n) > 0.6))
    m = int(0.25 * SR); i = int(0.62 * SR); x[i:i + m] += 0.7 * filt(r.standard_normal(m), 150, 2500) * np.exp(-tt(m) * 18)
    return vel * norm(x)
def footstep_b(vel=1.0, seed=15, hard=False):   # a boot on brick
    r = np.random.default_rng(seed); n = int(0.14 * SR); t = tt(n); x = filt(r.standard_normal(n), 300, 3500 if hard else 2200) * np.exp(-t * (55 if hard else 70)) + 0.5 * np.sin(2 * np.pi * 110 * t) * np.exp(-t * 45)
    return vel * norm(x)
def breeze(dur, seed=10, gust=0.18):
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    k = max(4, int(dur * gust)); lfo = np.interp(t, np.linspace(0, dur, k + 2), r.uniform(0.2, 1, k + 2))
    return norm(filt(r.standard_normal(n), 80, 1500) * lfo + 0.3 * filt(r.standard_normal(n), 2000, 6000) * lfo ** 2)
def heart(vel=1.0):   # a low double thump
    n = int(0.6 * SR); t = tt(n); x = np.zeros(n)
    for d, a in [(0, 1.0), (0.2, 0.7)]:
        i = int(d * SR); m = n - i; tm = tt(m); x[i:] += a * np.sin(2 * np.pi * np.cumsum(55 + 30 * np.exp(-tm * 30)) / SR) * np.exp(-tm * 14)
    return vel * norm(x)

fx = Bus()
# ---- 1. the walk (0 - 2.5): boots on the brick sidewalk at 1.35 m/s (a step every 0.41 s) ----
for k, at in enumerate(np.arange(0.12, 2.5, 0.41)): fx.add(footstep_b(0.8, 100 + k), at, 0.010, pan=0.1)
for k, at in enumerate(np.arange(0.3, 2.4, 0.52)): fx.add(footstep_b(0.6, 200 + k), at, 0.004, pan=-0.2)   # the woman walking towards us
# ---- 2. the wave (2.5 - 5.8): a rumble grows behind him; he turns (2.65 - 3.25) and runs (4.2 m/s) ----
fx.add(roar(3.5, 1.0, 31, 380) * np.linspace(0.15, 1, int(3.5 * SR)) ** 1.6, 2.4, 0.06, pan=-0.2)
for k, at in enumerate(np.arange(3.3, 5.8, 0.19)): fx.add(footstep_b(0.9, 300 + k, True), at, 0.012, pan=0.05)
fx.add(crash_wood(0.6, 41), 4.6, 0.012, pan=-0.5); fx.add(whoosh(0.6, 1.0), 5.35, 0.03)
# ---- 3. Boston from above: harbor wind, gulls ----
fx.add(whoosh(0.9, 0.7), 5.7, 0.012)
# ---- 5. lunchtime: the horse's clops (a gait cycle every 1.03 s), the dray's wheels, the El overhead ----
for k, at in enumerate(np.arange(10.4, 12.75, 1.03 / 4)): fx.add(clop(0.7 if k % 2 else 0.9, 400 + k), at + (0.04 if k % 4 > 1 else 0), 0.010, pan=0.25)
fx.add(wheels(2.4, 1.0, 41), 10.35, 0.006, pan=0.25); fx.add(snort(0.5), 11.9, 0.006, pan=0.25)
fx.add(el_train(3.0, 1.0, 42) * np.sin(np.pi * np.linspace(0, 1, int(3.0 * SR))) ** 1.2, 10.1, 0.03, pan=-0.1)
fx.add(el_train(2.6, 1.0, 43) * np.sin(np.pi * np.linspace(0, 1, int(2.6 * SR))), 0.0, 0.006, pan=0.3)
fx.add(el_train(2.4, 1.0, 44) * np.sin(np.pi * np.linspace(0, 1, int(2.4 * SR))), 8.2, 0.006, pan=-0.3)
# ---- 6. the tank: the steel groans under the load ----
fx.add(groan(1.6, 1.0, 48, 51), 13.6, 0.012); fx.add(groan(1.3, 1.0, 62, 52), 15.0, 0.010)
# ---- 7. the burst: rivets shear off on the scene's own timetable, then the seam tears and the wall opens (16.62) ----
for i in range(40):
    tp = 16.05 + 0.55 * np.sqrt(hsh(i, 11)); fx.add(rivet(0.8 + 0.2 * hsh(i, 12), 500 + i), tp, 0.022, pan=(hsh(i, 13) - 0.5) * 0.8)
fx.add(tear(1.3, 1.0), 16.55, 0.05); fx.add(boom(3.0, 1.0, 52, 26), 16.62, 0.07); fx.add(roar(9.0, 1.0, 61, 520) * np.minimum(1, np.linspace(0, 6, int(9.0 * SR))), 16.62, 0.055)
# ---- 8. the flood: sloshing, things breaking up as it spreads ----
for k, at in enumerate([17.9, 18.6, 19.3, 19.9, 20.6]): fx.add(glop(0.9, 600 + k, 0.5), at, 0.02, pan=(k % 3 - 1) * 0.5)
fx.add(crash_wood(0.7, 62), 18.3, 0.02, pan=-0.4); fx.add(crash_wood(0.6, 63), 20.2, 0.016, pan=0.4)
# ---- 9a. the house (wave reaches it at t = 21.52) and the fire station (22.9) ----
tA = lambda d: 21.1 + (tauHit(d) - 0.3) / 0.75
fx.add(roar(2.2, 1.0, 71, 600), 21.1, 0.05); fx.add(crash_wood(1.0, 72), tA(23.2), 0.06, pan=-0.2); fx.add(crash_wood(0.9, 73), tA(35.0), 0.05, pan=-0.5)
# ---- 9b. the El: the girders twist (23.87), the wagon is lifted and carried off ----
tB = lambda d: 23.2 + (tauHit(d) - 0.3) / 0.6
fx.add(roar(2.2, 1.0, 81, 600), 23.2, 0.045); fx.add(tear(1.6, 0.9, 82) * 0.8, tB(24.3), 0.05, pan=-0.2); fx.add(groan(1.5, 1.0, 40, 83), tB(24.3) + 0.3, 0.03)
fx.add(crash_wood(0.6, 84), tB(24.6), 0.025, pan=0.2)
# ---- 10 - 12. trapped, horses, rescue: thick sloshing, a horse's cries, boots pulled through the molasses ----
for k, at in enumerate(np.arange(25.35, 26.6, 0.31)): fx.add(glop(0.8, 700 + k, 0.35), at, 0.016, pan=-0.1)
fx.add(whinny(1.0, 1.1), 26.75, 0.035, pan=-0.15); fx.add(snort(0.8, 2), 27.7, 0.016, pan=-0.15); fx.add(whinny(0.8, 0.8, 9), 27.95, 0.02, pan=-0.15)
for k, at in enumerate(np.arange(26.7, 28.2, 0.28)): fx.add(glop(0.8, 720 + k, 0.4), at, 0.018, pan=-0.2)
for p, (t0, sp, pan) in enumerate([(28.2, 0.6, -0.3), (28.2, 0.55, 0.1), (28.3, 0.5, 0.3), (28.4, 0.45, 0.4)]):
    for k, at in enumerate(np.arange(t0 + 0.3 + p * 0.17, 31.2, 0.68 / sp)): fx.add(squelch_step(0.8, 800 + p * 20 + k), at, 0.014, pan=pan)
fx.add(bell(hz('E5'), 2.0, 0.6), 29.0, 0.004, pan=0.6); fx.add(bell(hz('E5'), 2.0, 0.6), 30.0, 0.004, pan=0.6)
# ---- 14. the flashback: thick drops landing in the two pails ----
for i in range(6):
    h = hsh(i, 61)
    for nn in range(40, 52):   # the scene's drop i lands when mod(t * 1.3 + h, 1) wraps to 0
        at = (nn - h) / 1.3
        if 33.35 < at < 37.3: fx.add(drip(0.7, 900 + i * 10 + nn, 1150 if i % 2 else 950), at, 0.004, pan=-0.25 if i % 2 else 0.25)
# ---- 15. the painters' brushes (a stroke each way, every 0.98 s), the rope creaking ----
for p in range(2):
    for k in range(10):
        at = 37.3 + ((np.pi / 2 - p * 1.7) % np.pi) / 3.2 + k * np.pi / 3.2
        if at < 41.7: fx.add(swish(0.7, 1000 + p * 20 + k), at, 0.006, pan=0.35 + 0.1 * p)
fx.add(groan(1.2, 0.4, 180, 1050) * 0.3, 38.4, 0.003, pan=0.4)
# ---- 16. the cleanup: the hose's spray, spades in the sand (each man's cycle is 2.6 s) ----
fx.add(norm(filt(nz(int(4.1 * SR)), 1200, 9000)) * env_pts([(0, 0), (0.3, 1), (3.8, 1), (4.1, 0)], int(4.1 * SR)), 41.75, 0.012, pan=0.35)
for j, off in enumerate([0, 1.6, 3.1]):
    for k in range(3):
        at = 41.75 + ((-np.pi / 2 - off) % (2 * np.pi)) / 2.4 + k * 2 * np.pi / 2.4
        if at < 45.7: fx.add(scrape(0.7, 1100 + j * 10 + k), at - 0.3, 0.010, pan=-0.3 + 0.3 * j)
# ---- overlay events ----
EV = json.load(open('events.json'))
for e in EV:
    k, at = e['kind'], e['t']
    if at > DUR: continue
    if k == 'title': fx.add(boom(2.2, 0.6, 46, 28), at, 0.04)
    elif k == 'hdr' and at > 1.0: fx.add(whoosh(0.35, 0.8), at - 0.18, 0.006)
    elif k == 'tick': fx.add(tick(0.4 if e.get('soft') else 0.7), at, 0.004 if e.get('soft') else 0.008, pan=-0.4)
    elif k in ('chip', 'card'): fx.add(paper(0.6, 0.25), at, 0.005)
    elif k == 'end': fx.add(paper(0.7, 0.4), at - 0.1, 0.008)
    elif k == 'big': fx.add(boom(3.0, 0.6, 44, 26), at, 0.035)
fx.y = reverb(fx.y, 1.3, 0.14, seed=7)

# ================= MUSIC =================
music = np.zeros((2, N))
def put(x, at, gain=1.0, pan=0.0):
    i = int(round(at * SR)); st = pan_st(x, pan) if x.ndim == 1 else x
    if i < 0: st = st[:, -i:]; i = 0
    L = min(st.shape[1], N - i)
    if L > 0: music[:, i:i + L] += gain * st[:, :L]
def trem(notes, dur, vel=1.0, rate=11, bright=3000):   # string tremolo
    x = strings(notes, dur, vel, 0.6, 0.6, bright, 0.003); n = len(x) if x.ndim == 1 else x.shape[-1]; t = tt(n)
    return x * (0.65 + 0.35 * np.sin(2 * np.pi * rate * t))
CH = {'Dm': ['D3', 'F3', 'A3', 'D4'], 'Bb': ['D3', 'F3', 'Bb3', 'D4'], 'Gm': ['D3', 'G3', 'Bb3', 'D4'], 'A': ['C#3', 'E3', 'A3', 'E4'], 'F': ['C3', 'F3', 'A3', 'C4'], 'C': ['C3', 'E3', 'G3', 'C4'], 'Dm9': ['D3', 'F3', 'A3', 'E4']}
BASS = {'Dm': 'D2', 'Bb': 'Bb1', 'Gm': 'G1', 'A': 'A1', 'F': 'F1', 'C': 'C2', 'Dm9': 'D2'}
MOTIF = [(0, 'D4', 1), (1, 'F4', 1), (2, 'A4', 1.5), (3.5, 'G4', 0.5), (4, 'F4', 1), (5, 'E4', 1), (6, 'D4', 2)]
def motif(t0, inst='piano', vel=0.3, oct=0, beat=BEAT, pan=0.0):
    for b, nm, d in MOTIF:
        f = hz(nm) * 2 ** oct; D = d * beat
        put(piano(f, max(1.4, D + 1.0), vel) if inst == 'piano' else horn(f, D + 0.2, vel) if inst == 'horn' else celesta(f, 1.8, vel) if inst == 'celesta' else strings([nm], D + 0.3, vel, 0.15, 0.4, 2600), t0 + b * beat, 1.0, pan)
# A. 0 - 5.8: the hook: a heartbeat, a high tremolo that climbs, single piano notes; a riser into the cut
for k, at in enumerate([0.2, 1.2, 2.15, 3.05, 3.9, 4.7]): put(heart(0.35 + 0.05 * k), at, 1.0)
put(trem(['A5', 'D6'], 5.5, 0.07, 12, 4200), 0.0, 1.0, pan=0.2); put(pad(['D2', 'A2'], 5.8, 0.18, 1.0, 0.3), 0.0, 1.0)
for at, nm in [(0.6, 'D5'), (1.9, 'F5'), (3.0, 'E5'), (3.9, 'C#5')]: put(piano(hz(nm), 2.4, 0.22), at, 1.0, pan=-0.2)
put(riser(2.4, 0.5, 200, 5000), 3.4, 1.0); put(troll(hz('D2'), 2.0, 0.1, 0.6), 3.8, 1.0)
# B. 5.8 - 10.35: Boston: a wide low chord, the piano motif; the narrator over sustained strings
put(boom(2.5, 0.5, 48, 28), 5.8, 1.0); put(strings(CH['Dm'] + ['A4'], 2.6, 0.2, 0.3, 0.9, 1500), 5.8, 1.0); put(strings(['D2'], 2.6, 0.2, 0.3, 0.9, 500), 5.8, 1.0)
put(strings(CH['Bb'] + ['F4'], 2.2, 0.18, 0.6, 0.9, 1500), 8.3, 1.0); put(strings(['Bb1'], 2.2, 0.18, 0.6, 0.9, 500), 8.3, 1.0)
motif(6.0, 'piano', 0.3, 0, BEAT * 0.75, -0.15)
# C. 10.35 - 16.0: lunchtime: a calm celesta tune with pizzicato bass, a little too sweet; it sours under the tank
TUNE = [(0, 'A4', 0.5), (0.5, 'D5', 0.5), (1, 'F5', 1), (2, 'E5', 0.5), (2.5, 'D5', 0.5), (3, 'C#5', 1), (4, 'D5', 0.5), (4.5, 'E5', 0.5), (5, 'F5', 0.5), (5.5, 'G5', 0.5), (6, 'A5', 2)]
for b, nm, d in TUNE: put(celesta(hz(nm), 1.6, 0.26), 10.45 + b * BEAT * 0.5, 1.0, pan=0.15)
for j, nm in enumerate(['D3', 'A2', 'D3', 'A2', 'Bb2', 'F2', 'A2', 'E2']): put(pizz(hz(nm), 0.32), 10.4 + j * BEAT * 0.5, 1.0, pan=-0.15)
put(pad(['D3', 'F3', 'A3'], 2.4, 0.12, 0.4, 0.6), 10.35, 1.0)
put(pad(['D2', 'A2'], 3.4, 0.22, 0.8, 0.4), 12.75, 1.0); put(trem(['D4', 'Eb4'], 3.2, 0.08, 9, 2200), 12.8, 1.0, pan=-0.2)
for j, nm in enumerate(['D3', 'D3', 'Eb3', 'D3']): put(pizz(hz(nm), 0.3), 12.9 + j * BEAT, 1.0)
put(strings(['A4', 'Bb4'], 2.0, 0.08, 1.2, 0.2, 2600), 14.0, 1.0, pan=0.25); put(heart(0.5), 14.6, 1.0); put(heart(0.55), 15.3, 1.0)
# D. 16.62: the burst: a full hit
put(brass(['D2', 'A2', 'D3', 'F3', 'A3'], 1.2, 0.5, 0.02, 0.8, 2200), 16.62, 1.0); put(timp(hz('D2'), 1.0, 2.0), 16.62, 1.0); put(cymbal(0.7, 3.0), 16.62, 1.0)
# E. 17.0 - 25.3: the wave: a driving string ostinato (eighths), brass chords, timpani on the bar, cymbal swells
OST = ['D3', 'D3', 'F3', 'D3', 'E3', 'D3', 'C3', 'D3']; PROG = ['Dm', 'Bb', 'Gm', 'A', 'Dm', 'Bb', 'Gm', 'A', 'Dm', 'Bb']
E8 = BEAT / 2; tE = 17.0
for bar, chd in enumerate(PROG):
    t0 = tE + bar * 4 * E8
    if t0 > 25.3: break
    root = {'Dm': 0, 'Bb': -4, 'Gm': -7, 'A': -5}[chd]
    for j, nm in enumerate(OST):
        f = hz(nm) * 2 ** (root / 12)
        n = int(E8 * 0.85 * SR); tn = tt(n); saw = 2 * ((f * tn) % 1) - 1; x = filt(saw, 80, 2400, 2) * seg(n, 0.008, 0.05); put(x * 0.11, t0 + j * E8, 1.0, pan=-0.15)
    put(brass(CH[chd], 4 * E8, 0.22, 0.08, 0.3, 1800), t0, 1.0, pan=0.15); put(strings([BASS[chd]], 4 * E8, 0.25, 0.05, 0.3, 500), t0, 1.0)
    put(timp(hz(BASS[chd]) * 2, 0.55, 1.2), t0, 1.0)
put(swell_cym(1.4, 0.4), 19.8, 1.0); put(swell_cym(1.0, 0.5), 22.1, 1.0); put(cymbal(0.45, 2.2), 23.2, 1.0); put(timp(hz('D2'), 0.8, 1.8), 23.87, 1.0)
put(strings(['D5', 'F5', 'A5'], 4.0, 0.08, 0.6, 1.2, 3200), 21.1, 1.0, pan=0.3)
# F. 25.3 - 31.25: trapped, horses, rescue: slow strings and piano
for at, chd, d in [(25.3, 'Dm', 1.5), (26.6, 'Bb', 1.7), (28.2, 'F', 1.6), (29.75, 'A', 1.6)]:
    put(strings(CH[chd], d + 0.6, 0.16, 0.25, 0.8, 1300), at, 1.0); put(strings([BASS[chd]], d + 0.6, 0.15, 0.25, 0.8, 450), at, 1.0)
for at, nm in [(25.5, 'A4'), (26.3, 'F4'), (26.8, 'D5'), (27.6, 'C5'), (28.4, 'A4'), (29.2, 'C5'), (29.9, 'C#5'), (30.6, 'E5')]: put(piano(hz(nm), 2.2, 0.22), at, 1.0, pan=-0.2)
# G. 31.25 - 33.3: 'even worse': a low brass sting and a heartbeat
put(brass(['D2', 'Eb2', 'A2'], 1.8, 0.3, 0.2, 1.0, 900), 31.3, 1.0); put(heart(0.5), 32.0, 1.0); put(heart(0.45), 32.8, 1.0); put(pad(['D2'], 2.0, 0.2, 0.3, 0.6), 31.3, 1.0)
# H. 33.3 - 41.75: the flashback: a ticking pizzicato and celesta, a muted pad; dissonance on 'not properly addressed'
for j in range(int((41.6 - 33.4) / (BEAT * 0.5))):
    at = 33.4 + j * BEAT * 0.5; put(pizz(hz(['D4', 'A3', 'F4', 'A3'][j % 4]) * (1.0 if at < 38.0 else 2 ** (1 / 12) if j % 8 == 7 else 1.0), 0.13), at, 1.0, pan=0.25 * (-1) ** j)
for at, nm in [(33.6, 'D6'), (34.9, 'C6'), (36.0, 'A5'), (37.6, 'Bb5'), (38.8, 'A5'), (40.0, 'G#5')]: put(celesta(hz(nm), 1.8, 0.2), at, 1.0, pan=0.1)
put(pad(['D3', 'A3'], 4.4, 0.16, 1.0, 0.8), 33.3, 1.0); put(pad(['Bb2', 'F3'], 4.4, 0.16, 1.0, 0.6), 37.3, 1.0)
put(strings(['A4', 'Bb4', 'E5'], 2.4, 0.1, 1.4, 0.4, 2400), 39.4, 1.0, pan=-0.2); put(strings(['D2'], 2.4, 0.16, 1.2, 0.4, 400), 39.4, 1.0)
# I. 41.75 - 45.85: the cleanup: warm piano and strings
for at, chd, d in [(41.75, 'F', 2.0), (43.8, 'C', 2.0)]: put(strings(CH[chd], d + 0.8, 0.15, 0.5, 0.9, 1400), at, 1.0); put(strings([BASS[chd]], d + 0.8, 0.14, 0.5, 0.9, 450), at, 1.0)
for b, nm in enumerate(['A4', 'C5', 'F5', 'E5', 'D5', 'C5', 'E5', 'G5']): put(piano(hz(nm), 2.0, 0.22), 41.9 + b * 0.5, 1.0, pan=-0.15)
# J. 45.85 - 50.6: the title: the motif on horns over full strings, settling on D
for at, chd, d in [(45.85, 'Dm', 1.8), (47.65, 'Bb', 1.2), (48.85, 'Dm9', 1.75)]:
    put(strings(CH[chd] + ['A4'], d + 1.0, 0.2, 0.4, 1.2, 1700), at, 1.0); put(strings([BASS[chd]], d + 1.0, 0.2, 0.4, 1.2, 500), at, 1.0)
motif(46.0, 'horn', 0.2, 0, BEAT * 0.6, 0.1); motif(46.0, 'piano', 0.18, 1, BEAT * 0.6, -0.15)
put(timp(hz('D2'), 0.6, 2.4), 48.85, 1.0); put(swell_cym(1.6, 0.3), 47.3, 1.0)
music = reverb(music, 2.4, 0.28, seed=11)

# ================= AMBIENCE (per scene, crossfaded at the cuts) =================
amb = np.zeros((2, N)); F = 0.25
def span_env(a, b, v=1.0):
    p = [(a, v)] if a <= 0 else [(a, 0), (a + F, v)]
    p += [(b, v), (b + F, 0)] if b < DUR else [(DUR, v)]
    return env_pts(p)
def bed(x_st, spans, gain): amb[:] += x_st * sum(span_env(a, b, 1.0) * v for a, b, v in spans) * gain
CITY = np.stack([murmur(DUR, 1.0, 1, 8), murmur(DUR, 1.0, 2, 8)])
bed(CITY, [(0, 2.5, 0.8), (8.3, 10.35, 0.6), (10.35, 16.0, 0.9), (33.3, 41.75, 0.6)], 0.006)
TRAF = np.stack([norm(filt(nz(N), 60, 500)), norm(filt(nz(N), 60, 500))]); bed(TRAF, [(0, 2.5, 1.0), (5.8, 16.0, 0.8), (33.3, 41.75, 0.6), (41.75, DUR, 0.5)], 0.008)
BR = np.stack([breeze(DUR, 101), breeze(DUR, 102)]); bed(BR, [(5.8, 8.3, 1.0), (12.75, 16.0, 0.7), (25.3, 33.3, 0.8), (41.75, DUR, 0.9)], 0.012)
WV = np.stack([waves(DUR, 1.0, 6.25, 5), waves(DUR, 1.0, 7.1, 6, phase=1.3)]); bed(WV, [(5.8, 8.3, 0.7), (31.25, 33.3, 0.8), (45.85, DUR, 0.8)], 0.012)
OOZE = np.stack([norm(filt(nz(N), 60, 300)), norm(filt(nz(N), 60, 300))]); bed(OOZE, [(25.3, 33.3, 1.0)], 0.01)
gl = np.zeros(N)
for at in [0.9, 6.3, 7.4, 13.4, 31.8, 46.4, 47.8, 49.3]: b = gull(0.7, 0.45); i = int(at * SR); gl[i:i + len(b)] += b
amb += pan_st(gl, -0.35) * 0.004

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
fx.y *= 2.5; amb *= 2.0
mix = np.stack([voice, voice]) * 0.95 + music * music_g * (1 - 0.38 * duckv) + fx.y * (1 - 0.42 * duckv) + amb * (1 - 0.25 * duckv)
fo = int(1.0 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')

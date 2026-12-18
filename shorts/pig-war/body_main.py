# ================= THE PIG WAR (San Juan Island, 1859): score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is an original piece in D major / B minor (96 bpm) built on a fife-and-drum sound, as a US Army company of
# 1859 would have marched to: a sneaky pizzicato for the pig; a snare roll under the standoff; a pastoral fife on the farm
# that drains away to silence before the shot; a comic-tense bassoon-like figure for the Company; a map ostinato that
# grows; a fife-and-drum quickstep locked to the soldiers' steps; low brass for the frigates; a build in the redoubt that
# hits on 'war'; a drop to a lone celesta for 'not a single shot'; warm strings for the handshake; a stately chorale for
# Berlin; a full chord on 'United States'; a tiptoe question; a tuba 'bwomp' after 'The pig.'; and the fife tune again,
# settling in D.
# Sound effects follow the numbers the picture uses (walking speeds and the cast's stride, the pig's rooting rhythm, the
# shot at 10.26, the shovels, the gun crew, the handshake at 36.6, the Kaiser's pen 39.4 - 40.9) and the overlay's
# event list (events.json).
BEAT = 60 / 96

# ---------------- SFX for this short ----------------
def tick(vel=1.0):
    n = int(0.03 * SR); t = tt(n); x = np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 260) + 0.4 * filt(nz(n), 3000, 9000) * np.exp(-t * 400)
    return vel * norm(x)
def snare(vel=1.0, seed=None, dur=0.22):   # a rope-tensioned field drum: gut snares rattling over a dull shell tone
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    x = filt(r.standard_normal(n), 1200, 8000) * np.exp(-t * 22) + 0.6 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 35) + 0.3 * np.sin(2 * np.pi * 330 * t) * np.exp(-t * 50)
    return vel * norm(x) * np.minimum(1, t / 0.001)
def snare_roll(dur, v0=0.2, v1=1.0, rate=22, seed=3):   # a buzz roll that swells
    r = np.random.default_rng(seed); n = int(dur * SR); x = np.zeros(n)
    for k, at in enumerate(np.arange(0, dur - 0.05, 1 / rate)):
        b = snare(1.0, int(r.integers(1e6)), 0.08) * (v0 + (v1 - v0) * at / dur) * r.uniform(0.75, 1.0); i = int(at * SR); L = min(len(b), n - i); x[i:i + L] += b[:L]
    return norm(x) * max(v0, v1)
def bass_drum(vel=1.0):
    n = int(0.5 * SR); t = tt(n); f = 60 + 30 * np.exp(-t * 30)
    return vel * norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) + 0.2 * filt(nz(n), 100, 900) * np.exp(-t * 40))
def fife(f, dur, vel=1.0, seed=0):   # a wooden fife: a breathy, nearly pure tone with a little second harmonic and a chiff
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    fr = f * (1 + 0.004 * np.sin(2 * np.pi * 5.4 * t) * np.minimum(1, t / 0.25)); ph = np.cumsum(fr) / SR
    x = np.sin(2 * np.pi * ph) + 0.18 * np.sin(4 * np.pi * ph) + 0.05 * np.sin(6 * np.pi * ph)
    x += 0.12 * filt(r.standard_normal(n), f * 0.8, f * 3) + 0.5 * filt(r.standard_normal(n), 2000, 8000) * np.exp(-t * 60)
    return vel * norm(x) * seg(n, 0.025, min(0.12, dur * 0.3))
def tuba(f, dur, vel=1.0): return brass([f], dur, vel, 0.05, min(0.3, dur * 0.4), 700, 0.002)
def bassoon(f, dur=0.25, vel=1.0):   # a staccato double-reed buzz
    n = int(dur * SR); t = tt(n); ph = f * t; x = 2 * (ph % 1) - 1
    return vel * norm(filt(x, 120, 1600, 2) + 0.4 * filt(x, 400, 700, 2)) * seg(n, 0.012, 0.06)
def grunt(vel=1.0, dur=0.28, f0=150, seed=0):   # a pig's grunt: a pulsed, nasal buzz falling in pitch
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); k = t / dur
    f = f0 * (1.15 - 0.35 * k) * (1 + 0.03 * r.standard_normal()); ph = np.cumsum(f) / SR
    pulses = np.maximum(0, np.sin(2 * np.pi * ph)) ** 6 + 0.2 * r.standard_normal(n) * 0.3
    am = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 26 * t))   # the rattle of a grunt
    x = filt(pulses, 250, 600, 2) + 0.8 * filt(pulses, 800, 1300, 2) + 0.3 * filt(pulses, 2000, 2800, 2)
    return vel * norm(x * am) * np.sin(np.pi * k) ** 0.5
def oink(vel=1.0, dur=0.36, seed=1):   # the comic squeal-oink: a voiced rise and fall, nasal
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); k = t / dur
    f = 380 + 520 * np.sin(np.pi * np.minimum(1, k * 1.25)) ** 1.3; ph = np.cumsum(f) / SR
    src = np.maximum(0, np.sin(2 * np.pi * ph)) ** 3 + 0.1 * r.standard_normal(n)
    x = filt(src, 600, 1400, 2) + 0.7 * filt(src, 1800, 2600, 2) + 0.2 * filt(src, 3200, 4200, 2)
    return vel * norm(x) * np.sin(np.pi * k) ** 0.6
def snuffle(vel=1.0, seed=2):   # a pig rooting: two or three wet, nasal sniffs
    r = np.random.default_rng(seed); n = int(0.45 * SR); x = np.zeros(n)
    for j in range(r.integers(2, 4)):
        m = int(0.09 * SR); tm = tt(m); b = filt(r.standard_normal(m), 500, 2600) * np.sin(np.pi * tm / 0.09) ** 2 * (1 + 0.6 * np.sin(2 * np.pi * 70 * tm))
        i = int(j * 0.12 * SR); x[i:i + m] += b * r.uniform(0.6, 1)
    return vel * norm(x)
def rifle(vel=1.0, seed=4):   # a muzzle-loading rifle: a crack, a black-powder boom, and its echo off the firs
    r = np.random.default_rng(seed); n = int(2.6 * SR); t = tt(n)
    crack = filt(r.standard_normal(n), 800, 10000) * np.exp(-t * 90)
    body = filt(r.standard_normal(n), 40, 700) * np.exp(-t * 9) + 0.8 * np.sin(2 * np.pi * (55 + 40 * np.exp(-t * 20)) * t) * np.exp(-t * 7)
    x = norm(crack) + 1.3 * norm(body)
    for d, g, lp in [(0.32, 0.35, 2500), (0.61, 0.22, 1800), (0.95, 0.12, 1200), (1.4, 0.06, 900)]:   # echoes
        i = int(d * SR); e = filt(x[:n - i], 60, lp); x[i:] += g * e
    return vel * norm(x) * np.minimum(1, t / 0.0006)
def baa(vel=1.0, dur=0.7, f0=290, seed=5):   # a sheep (the Company kept a big flock at Belle Vue)
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); k = t / dur
    f = f0 * (1 + 0.08 * np.sin(np.pi * k)) * (1 + 0.03 * np.sin(2 * np.pi * 7 * t)); ph = np.cumsum(f) / SR
    src = 2 * (ph % 1) - 1; am = 0.55 + 0.45 * np.sin(2 * np.pi * 7.5 * t) ** 2
    x = filt(src, 600, 900, 2) + 0.8 * filt(src, 1100, 1500, 2) + 0.3 * filt(src, 2400, 3000, 2) + 0.05 * filt(r.standard_normal(n), 1000, 5000)
    return vel * norm(x * am) * seg(n, 0.05, 0.2)
def dig(vel=1.0, seed=None):   # a spade biting into gravelly earth, then the toss
    r = np.random.default_rng(seed); n = int(0.35 * SR); t = tt(n)
    bite = filt(r.standard_normal(n), 300, 5000) * np.exp(-t * 30) * (r.random(n) > 0.3) + 0.4 * np.sin(2 * np.pi * 120 * t) * np.exp(-t * 40)
    ting = 0.15 * np.sin(2 * np.pi * r.uniform(2400, 3100) * t) * np.exp(-t * 35)
    return vel * norm(bite + ting) * np.minimum(1, t / 0.001)
def toss(vel=1.0, seed=None):   # earth landing on the spoil heap
    r = np.random.default_rng(seed); n = int(0.4 * SR); t = tt(n)
    return vel * norm(filt(r.standard_normal(n), 150, 3500) * np.exp(-t * 12) * (r.random(n) > 0.5) * np.minimum(1, t / 0.02))
def creak(vel=1.0, dur=0.6, f=6.0, seed=7, lo=250, hi=1400):   # wood or iron creak: stick-slip pulses through a resonance
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = np.zeros(n)
    rate = f * (1 + 0.6 * np.sin(np.pi * t / dur)); ph = np.cumsum(rate * 12) / SR
    x = (np.diff(np.floor(ph), prepend=0) > 0).astype(float) * (0.5 + 0.5 * r.random(n))
    return vel * norm(filt(x, lo, hi, 2) + 0.5 * filt(x, hi, hi * 2, 2)) * np.sin(np.pi * t / dur) ** 0.7
def wheel(dur, vel=1.0, seed=8):   # a gun carriage's iron-shod wheels grinding over gravel
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    x = filt(r.standard_normal(n), 80, 1800) * (r.random(n) > 0.6) + 0.6 * filt(r.standard_normal(n), 40, 200) * (0.7 + 0.3 * np.sin(2 * np.pi * 3 * t))
    return vel * norm(x) * seg(n, 0.2, 0.3)
def ship_bell(vel=1.0):
    return vel * norm(bell(hz('B5'), 2.4, 1.0) + 0.35 * bell(hz('B5') * 2.76, 2.4, 0.7) + 0.2 * bell(hz('B5') * 0.5, 2.4, 1.0))
def quill(dur, vel=1.0, seed=9):   # a steel nib scratching across thick paper
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    strokes = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (5 + 3 * np.sin(2 * np.pi * 0.7 * t)) * t))
    x = filt(r.standard_normal(n), 2500, 9000) * strokes * (0.6 + 0.4 * r.random(n)) + 0.3 * filt(r.standard_normal(n), 700, 2000) * strokes
    return vel * norm(x) * seg(n, 0.03, 0.08)
def clock_tick(vel=1.0, f=2100):
    n = int(0.04 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 200) + 0.5 * filt(nz(n), 2000, 8000) * np.exp(-t * 300))
def chirp(vel=1.0, seed=11):   # a small songbird's two-note call
    r = np.random.default_rng(seed); n = int(0.35 * SR); x = np.zeros(n)
    for j, (f0, f1) in enumerate([(4200, 5200), (5400, 3900)]):
        m = int(0.08 * SR); tm = tt(m); f = f0 + (f1 - f0) * tm / 0.08
        i = int(j * 0.13 * SR); x[i:i + m] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tm / 0.08) ** 2
    return vel * norm(x)
def glove(vel=1.0):   # a gloved handshake: a soft clasp
    n = int(0.15 * SR); t = tt(n); return vel * norm(filt(nz(n), 300, 3000) * np.exp(-t * 35) + 0.4 * np.sin(2 * np.pi * 140 * t) * np.exp(-t * 50))
def cloth(vel=1.0, dur=0.35):
    n = int(dur * SR); t = tt(n); return vel * norm(filt(nz(n), 1500, 7000) * np.sin(np.pi * t / dur) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t)))
def marker(dur, vel=1.0, seed=12):   # a line drawn on the map: a soft felt-tip squeak and hiss
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    return vel * norm(filt(r.standard_normal(n), 1800, 6000) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t)) + 0.2 * np.sin(2 * np.pi * 1300 * t)) * seg(n, 0.05, 0.1)
def breeze(dur, seed=10, gust=0.18):   # light island wind
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    k = max(4, int(dur * gust)); lfo = np.interp(t, np.linspace(0, dur, k + 2), r.uniform(0.2, 1, k + 2))
    return norm(filt(r.standard_normal(n), 80, 1500) * lfo + 0.3 * filt(r.standard_normal(n), 2000, 6000) * lfo ** 2)

fx = Bus()
def steps(times, vel, pan=0.0, seed=0, soft=True):
    r = np.random.default_rng(seed)
    for at in times: fx.add(footstep(1.0, soft), at, vel * r.uniform(0.75, 1.0), pan=pan + r.uniform(-0.08, 0.08))
def walk_times(t0, dist, speed, stride, t_end=99, t_start=-99):
    out, k = [], 0
    while True:
        at = t0 + (stride * (k + 0.5)) / speed
        if at > t0 + dist / speed or at > t_end: return out
        if at >= t_start: out.append(at)
        k += 1
STR = lambda k: 2 * 0.74 * np.sin(0.48 * k)       # the cast's step length at gait k (blocky.js)
ROOT_T = lambda a, b: [(np.pi / 2 + 2 * np.pi * n) / 6.3 for n in range(60) if a <= (np.pi / 2 + 2 * np.pi * n) / 6.3 < b]   # pig.js: the snout nudges at the peaks of sin(6.3 t)
SHOT = 10.26

# ---- 1. hook: the pig rooting in the potatoes, close up ----
for j, at in enumerate(ROOT_T(0.0, 2.95)): fx.add(snuffle(1.0, 20 + j), at - 0.05, 0.03, pan=0.1)
fx.add(grunt(1.0, 0.3, 140, 1), 0.85, 0.05, pan=0.1); fx.add(grunt(1.0, 0.22, 165, 2), 2.25, 0.04, pan=0.1)
# ---- 2. the standoff: a ship's bell far across the bay ----
fx.add(ship_bell(1.0), 3.3, 0.008, pan=-0.3); fx.add(ship_bell(0.8), 3.75, 0.006, pan=-0.3)
# ---- 3. the farm: Cutlar's boots (1.05 m/s), the pig still rooting off to the side ----
steps(walk_times(5.75, 0.65 + 1.47, 1.05, STR(0.8)), 0.03, pan=-0.2, seed=1)
fx.add(creak(1.0, 0.7, 4, 30, 300, 1200), 5.4, 0.012, pan=-0.35)      # the cabin door
for j, at in enumerate(ROOT_T(5.35, 9.45)): fx.add(snuffle(1.0, 40 + j), at - 0.05, 0.012, pan=0.35)
fx.add(grunt(1.0, 0.25, 150, 3), 6.9, 0.02, pan=0.35); fx.add(grunt(1.0, 0.3, 135, 4), 8.6, 0.022, pan=0.35)
# ---- 4. the shot: the hammer cocks, the rifle fires at 10.26; birds burst from the firs ----
fx.add(click(1.0, 0.01, 1500, 7000), 9.98, 0.03, pan=-0.05); fx.add(click(0.8, 0.008, 2000, 8000), 10.05, 0.02, pan=-0.05)
fx.add(rifle(1.0, 4), SHOT, 0.36)
for k in range(10): fx.add(flap(0.6, 1.0, 34 + k), 10.34 + k * 0.035, 0.012, pan=-0.4 + 0.08 * k)
# ---- 5. the Company's farm: sheep; Griffin sets off (0.95 m/s from t = 10.5) ----
fx.add(baa(1.0, 0.7, 300, 5), 11.35, 0.016, pan=0.4); fx.add(baa(1.0, 0.55, 340, 6), 12.25, 0.011, pan=0.5)
steps(walk_times(10.5, 8.3, 0.95, STR(0.8), 13.0, 11.1), 0.012, pan=0.3, seed=2)
# ---- 6. the argument ----
fx.add(cloth(1.0), 13.45, 0.02, pan=0.15); fx.add(cloth(0.8), 13.9, 0.018, pan=0.15); fx.add(cloth(0.7), 14.4, 0.012, pan=-0.15)
# ---- 7. the map: the island pulses; the two lines are drawn ----
fx.add(marker(1.2, 1.0, 12), 18.6, 0.012, pan=-0.2); fx.add(marker(1.2, 1.0, 13), 19.5, 0.012, pan=0.2)
# ---- 8. the landing: nine men in step at 1.25 m/s (their phase started at t = 20.3) ----
MARCH = walk_times(20.3, 25, 1.25, STR(0.75), 23.5, 21.6)
for P in range(9): steps([x + 0.006 * (P % 3) for x in MARCH], 0.016, pan=-0.3 + 0.07 * P, seed=60 + P, soft=False)
for at in MARCH[::2]: fx.add(cloth(0.5, 0.15), at, 0.006, pan=0.1)   # kit jingling with the step
# ---- 9. the ships: a bell, gulls, a creak of rigging carried across the water ----
fx.add(ship_bell(1.0), 23.85, 0.012, pan=-0.2); fx.add(ship_bell(0.85), 24.25, 0.01, pan=-0.2)
for at, pan in [(24.4, 0.4), (25.2, -0.3), (25.6, 0.2)]: fx.add(gull(0.8, 0.45), at, 0.01, pan=pan)
# ---- 10. the redoubt: three spades on the scene's dig cycle (1.25 Hz), the gun hauled up on its wheels ----
for i, pan in enumerate([-0.35, 0.1, -0.1]):
    for n in range(-1, 6):
        at = (n - i * 0.37) / 1.25 + 0.5 / 1.25   # the blade bites at the bottom of each stroke (dig = 1 at ph 0.5)
        if 25.95 <= at < 28.6: fx.add(dig(1.0, int(at * 100) + i), at, 0.03, pan=pan); fx.add(toss(1.0, int(at * 77) + i), at + 0.38, 0.012, pan=pan - 0.1)
fx.add(wheel(2.3, 1.0, 8), 25.95, 0.02, pan=0.25); fx.add(creak(1.0, 0.8, 5, 31, 400, 1600), 26.3, 0.01, pan=0.25); fx.add(creak(1.0, 0.7, 7, 32, 400, 1600), 27.4, 0.008, pan=0.25)
# ---- 11. the frigate's deck: timbers creaking, the ensign flapping, water against the hull ----
for at, d, s in [(28.75, 0.9, 33), (29.9, 1.1, 34), (30.9, 0.7, 35)]: fx.add(creak(1.0, d, 3.5, s, 200, 900), at, 0.014, pan=-0.2)
fx.add(flap(2.8, 0.6, 16), 28.65, 0.006, pan=0.3)
# ---- 12. 'not a single shot': the bird glides in and lands on the muzzle at 34.15, then calls ----
fx.add(flap(0.6, 0.8, 30), 33.5, 0.012, pan=0.3); fx.add(flap(0.3, 0.7, 26), 34.05, 0.01, pan=0.1)
fx.add(chirp(1.0, 11), 34.55, 0.012, pan=0.05); fx.add(chirp(0.8, 12), 35.0, 0.009, pan=0.05)
# ---- 13. peace: two officers walk in (0.95 and 1.0 m/s) and shake hands at 36.6 ----
steps(walk_times(35.2, 2.22, 0.95, STR(0.8)), 0.022, pan=-0.3, seed=3); steps(walk_times(35.2, 2.42, 1.0, STR(0.8)), 0.022, pan=0.3, seed=4)
fx.add(glove(1.0), 36.62, 0.03); fx.add(cloth(0.8, 0.3), 36.55, 0.016)
# ---- 14. Berlin: the pen dipped, the signature (39.4 - 40.9), the paper set down ----
fx.add(click(0.5, 0.01, 1500, 5000), 39.2, 0.008, pan=0.1); fx.add(quill(1.5, 1.0, 9), 39.4, 0.014, pan=0.1)
fx.add(paper(0.6, 0.3), 41.0, 0.012, pan=0.1)
# ---- 15. the award: the British line wiped away (41.4 - 41.9), the island turns blue (41.6 - 42.3) ----
fx.add(whoosh(0.5, 0.7), 41.4, 0.012, pan=0.2); fx.add(riser(0.7, 0.4, 2000, 8000), 41.6, 0.006)
# ---- 17. the end: the comic button after 'The pig.' (46.02 - 46.72) ----
fx.add(oink(1.0, 0.36, 1), 46.95, 0.05); fx.add(grunt(1.0, 0.25, 150, 7), 47.5, 0.02, pan=0.15)
# ---- overlay events ----
EV = json.load(open('events.json'))
for e in EV:
    k, at = e['kind'], e['t']
    if at > DUR: continue
    if k == 'title': fx.add(boom(2.2, 0.7, 50, 30), at, 0.05)
    elif k == 'hdr' and at > 1.0: fx.add(whoosh(0.35, 0.8), at - 0.18, 0.006)
    elif k == 'tick': fx.add(tick(0.4 if e.get('soft') else 0.7), at, 0.005 if e.get('soft') else 0.009, pan=-0.4)
    elif k in ('chip', 'card'): fx.add(paper(0.6, 0.25), at, 0.006)
    elif k == 'end': fx.add(paper(0.7, 0.4), at - 0.1, 0.01)
fx.y = reverb(fx.y, 1.2, 0.12, seed=7)

# ================= MUSIC =================
music = np.zeros((2, N))
def put(x, at, gain=1.0, pan=0.0):
    i = int(round(at * SR)); st = pan_st(x, pan) if x.ndim == 1 else x
    if i < 0: st = st[:, -i:]; i = 0
    L = min(st.shape[1], N - i)
    if L > 0: music[:, i:i + L] += gain * st[:, :L]
CH = {'D': ['D3', 'A3', 'D4', 'F#4'], 'G': ['G2', 'D3', 'G3', 'B3'], 'A': ['A2', 'E3', 'A3', 'C#4'], 'Bm': ['B2', 'F#3', 'B3', 'D4'],
      'Em': ['E3', 'B3', 'E4', 'G4'], 'F#': ['F#2', 'C#3', 'F#3', 'A#3'], 'A7': ['A2', 'E3', 'G3', 'C#4'], 'Dsus': ['D3', 'A3', 'D4', 'G4'],
      'F#m': ['F#2', 'C#3', 'F#3', 'A3'], 'Gmaj7': ['G2', 'D3', 'F#3', 'B3']}
ROOT = {k: v[0] for k, v in CH.items()}
def up(n, o=1): return n[:-1] + str(int(n[-1]) + o)
def chords(seq, t0, L, vel=0.5, kind='strings', bright=1500, att=0.5, bass=0.55):
    for k, c in enumerate(seq):
        at = t0 + k * L
        if kind == 'strings': put(strings(CH[c], L + 0.6, vel, att, 0.8, bright), at)
        else: put(pad(CH[c], L + 0.8, vel, att, 1.0), at)
        if bass: put(strings([up(ROOT[c], -1)], L + 0.6, vel * bass, att, 0.8, 500), at)
def ostinato(seq, t0, L, vel=0.2, step=BEAT / 4, inst='str', t_end=None, crescendo=0.0, pat=(0, 2, 1, 2)):
    for k, c in enumerate(seq):
        notes = CH[c]; m = int(round(L / step))
        for j in range(m):
            at = t0 + k * L + j * step
            if t_end and at >= t_end: return
            v = vel * (1 + crescendo * (at - t0) / max(1e-3, (t_end or t0 + len(seq) * L) - t0)) * (1.15 if j % 4 == 0 else 0.85)
            f = hz(notes[pat[j % len(pat)]])
            s = pizz(f, v) if inst == 'pizz' else strings([f], step * 1.1, v, 0.01, 0.05, 2200, 0.0)
            put(s, at, 1.0, pan=0.3 * np.sin(j * 1.3))
def melody(notes, t0, vel=0.32, inst='fife', pan=-0.1, beat=BEAT):   # [(beat offset, note, beats), ...]
    for b, nm, d in notes:
        f = hz(nm); D = d * beat
        s = fife(f, D * 0.92 + 0.05, vel, int(b * 10)) if inst == 'fife' else piano(f, max(1.2, D + 0.9), vel) if inst == 'piano' else horn(f, D + 0.3, vel) if inst == 'horn' \
            else celesta(f, 1.8, vel) if inst == 'celesta' else glock(f, 1.4, vel) if inst == 'glock' else pizz(f, vel) if inst == 'pizz' else bassoon(f, min(0.3, D * 0.8), vel) if inst == 'bassoon' \
            else tuba(f, D * 0.9, vel) if inst == 'tuba' else strings([nm], D + 0.4, vel, 0.2, 0.5, 2600)
        put(s, t0 + b * beat, 1.0, pan=pan)
def drum(t0, t1, per, vel=0.3, pat='march', seed=0):   # field drum patterns: 'march' (flam on 1, taps), 'taps'
    r = np.random.default_rng(seed); at = t0; j = 0
    while at < t1 - 1e-6:
        acc = 1.0 if j % 4 == 0 else 0.6 if j % 2 == 0 else 0.45
        if pat == 'march' and j % 4 == 0: put(snare(vel * 0.5, int(r.integers(1e6))), at - 0.025, 1.0, pan=0.1)
        put(snare(vel * acc, int(r.integers(1e6))), at, 1.0, pan=0.1)
        if pat == 'march' and j % 8 == 6:   # a little three-stroke ruff
            for q in range(3): put(snare(vel * 0.4, int(r.integers(1e6)), 0.1), at + per * 0.5 + q * per / 6, 1.0, pan=0.1)
        at += per; j += 1
# the fife tune: a jaunty quickstep in D (original), heard on the farm, in the march, and at the end
TUNE = [(0, 'A4', 0.5), (0.5, 'D5', 0.5), (1, 'D5', 0.5), (1.5, 'E5', 0.5), (2, 'F#5', 0.75), (2.75, 'E5', 0.25), (3, 'D5', 1),
        (4, 'F#5', 0.5), (4.5, 'G5', 0.5), (5, 'A5', 0.75), (5.75, 'G5', 0.25), (6, 'F#5', 0.5), (6.5, 'E5', 0.5), (7, 'D5', 0.5), (7.5, 'E5', 0.5)]
TUNE_END = [(0, 'F#5', 0.5), (0.5, 'E5', 0.5), (1, 'D5', 0.5), (1.5, 'C#5', 0.5), (2, 'D5', 2)]

# A. 0 - 2.95: the hook: a sneaky pizzicato (the pig in the potatoes), a woodblock; a hit with the title at 0.3
put(timp(hz('D2'), 0.6), 0.3, 1.0); put(pizz(hz('D2'), 0.4), 0.3, 1.0)
for j, (b, nm) in enumerate([(1, 'D3'), (1.5, 'F#3'), (2, 'A3'), (2.5, 'F#3'), (3, 'G3'), (3.5, 'B3'), (4, 'A3')]): put(pizz(hz(nm), 0.22), 0.3 + b * BEAT, 1.0, pan=0.2 * (-1) ** j)
for b in (1.25, 2.25, 3.25): put(woodblock(0.18, 1200), 0.3 + b * BEAT, 1.0, pan=-0.3)
put(bassoon(hz('D2'), 0.25, 0.25), 0.3 + 4.5 * BEAT, 1.0); put(bassoon(hz('A1'), 0.25, 0.25), 2.75, 1.0)
# B. 2.95 - 5.35: 'nearly caused a war': a snare roll swelling under low strings in B minor; a distant horn call
chords(['Bm', 'F#'], 2.95, 1.2, 0.2, 'strings', 1100, 0.3, bass=0.6)
put(snare_roll(2.2, 0.05, 0.35, 22, 3), 3.0, 0.5); put(timp(hz('B1'), 0.6), 2.97, 1.0)
put(horn(hz('F#3'), 0.6, 0.18), 3.35, 1.0, pan=-0.2); put(horn(hz('B3'), 1.0, 0.18), 3.95, 1.0, pan=-0.2)
# C. 5.35 - 9.9: the farm: the fife tune over a pastoral pad; it thins out when Cutlar sees the pig, then tremolo strings
FS = ['D', 'G', 'D']; chords(FS, 5.35, 1.2, 0.12, 'pad', att=0.4, bass=0.4)
for j in range(6): put(pizz(hz(up(ROOT[FS[j // 2]], -1)) if j % 2 == 0 else hz(CH[FS[j // 2]][2]), 0.16), 5.35 + j * 0.6, 1.0, pan=0.15)
melody(TUNE[:10], 5.4, 0.13, 'fife', pan=-0.15)
put(strings(['F#4', 'G4'], 1.9, 0.05, 1.0, 0.4, 3000, 0.02), 8.0, 1.0, pan=0.3); put(strings(['B2', 'F#3'], 1.9, 0.12, 0.8, 0.4, 900), 8.0, 1.0)
put(riser(1.3, 0.12, 400, 3000), 8.6, 1.0)
# (9.9 - 10.26: silence, so the shot lands alone) D. the shot: a low hit and a held, uneasy chord
put(boom(2.4, 0.5, 52, 28), SHOT, 1.0); put(strings(['B2', 'F#3', 'C4'], 0.9, 0.12, 0.25, 0.6, 1100), SHOT + 0.25, 1.0)
# E. 11.1 - 15.0: the Company and the argument: a comic-tense bassoon-and-pizz figure in B minor; a stab on 'wasn't happy'
seq = ['Bm', 'Em', 'F#', 'Bm', 'Em', 'F#']; L = 2 * BEAT
for k, c in enumerate(seq):
    for j in range(4):
        at = 11.1 + k * L + j * BEAT / 2
        if at < 15.0: put(bassoon(hz(up(ROOT[c], -1)) if j % 2 == 0 else hz(CH[c][1]), 0.22, 0.2 if j % 2 == 0 else 0.14), at, 1.0, pan=-0.1)
chords(seq, 11.1, L, 0.1, 'pad', att=0.2, bass=0.0)
put(brass(['B2', 'F#3', 'B3', 'D4'], 0.5, 0.3, 0.02, 0.3, 1600), 13.32, 1.0); put(timp(hz('B1'), 0.6), 13.32, 1.0)
for at in np.arange(13.4, 15.0, BEAT / 2): put(snare(0.08, int(at * 100), 0.12), at, 1.0, pan=0.2)
put(strings(['B3', 'C4'], 1.4, 0.05, 0.6, 0.4, 3000, 0.02), 13.6, 1.0, pan=0.3)
# F. 15.0 - 21.6: the map: a pizzicato-and-string ostinato that grows through B minor - G - D - A; drum taps; a riser to the landing
seq = ['Bm', 'G', 'D', 'A', 'Bm', 'G', 'Em', 'F#']; L = (21.6 - 15.0) / 8
chords(seq, 15.0, L, 0.16, 'strings', 1300, 0.3, bass=0.5)
ostinato(seq, 15.0, L, 0.1, BEAT / 4, 'str', t_end=21.55, crescendo=0.8)
for at in (15.0, 18.3): put(timp(hz('B1'), 0.5), at, 1.0)
drum(18.3, 21.55, BEAT, 0.07, 'taps', 5)
put(horn(hz('B3'), 1.2, 0.18), 16.8, 1.0); put(horn(hz('D4'), 1.0, 0.2), 18.6, 1.0); put(horn(hz('C#4'), 1.2, 0.2), 19.5, 1.0)
put(riser(1.6, 0.25, 300, 5000), 20.0, 1.0); put(rev_cymbal(1.0, 0.2), 20.6, 1.0)
# G. 21.6 - 23.5: the landing: a fife-and-drum quickstep locked to the soldiers' steps (one step = one eighth note)
SP = MARCH[1] - MARCH[0]
put(brass(['D3', 'A3', 'D4', 'F#4'], 0.6, 0.3, 0.02, 0.4, 2000), 21.6, 1.0); put(cymbal(0.18, 1.6), 21.6, 1.0)
drum(MARCH[0], 23.5, SP, 0.22, 'march', 7)
for at in MARCH[::2]: put(bass_drum(0.3), at, 1.0)
melody(TUNE, MARCH[0], 0.16, 'fife', pan=-0.1, beat=2 * SP)
chords(['D', 'A'], 21.6, 0.95, 0.12, 'strings', 1500, 0.1, bass=0.6)
# H. 23.5 - 25.95: the warships: low brass and timpani in B minor, heavy and slow
put(brass(['B1', 'F#2', 'B2'], 1.3, 0.38, 0.08, 0.6, 1100), 23.5, 1.0); put(timp(hz('B1'), 0.8), 23.5, 1.0)
put(brass(['G1', 'D2', 'G2'], 1.2, 0.36, 0.08, 0.6, 1100), 24.75, 1.0); put(timp(hz('G1'), 0.7), 24.75, 1.0)
put(strings(['B3', 'D4', 'F#4'], 2.5, 0.08, 0.5, 0.6, 1500), 23.5, 1.0); put(troll(hz('B1'), 1.2, 0.1, 0.5), 24.75, 1.0)
# I. 25.95 - 29.58: the redoubt: the drum and the ostinato build; a full hit on 'war' (29.58)
seq = ['Bm', 'G', 'Em', 'F#']; L = (29.58 - 25.95) / 4
chords(seq, 25.95, L, 0.18, 'strings', 1300, 0.3, bass=0.6)
ostinato(seq, 25.95, L, 0.11, BEAT / 4, 'str', t_end=29.5, crescendo=1.0)
drum(25.95, 28.6, BEAT / 2, 0.1, 'march', 8); put(snare_roll(1.0, 0.15, 0.6, 24, 9), 28.58, 0.45)
put(horn(hz('F#3'), 0.9, 0.22), 26.0, 1.0); put(horn(hz('B3'), 0.9, 0.22), 26.9, 1.0); put(horn(hz('D4'), 0.9, 0.24), 27.8, 1.0)
put(riser(1.0, 0.25, 300, 6000), 28.6, 1.0)
put(brass(['B1', 'F#2', 'B2', 'D3', 'F#3'], 1.6, 0.38, 0.02, 1.2, 2200), 29.58, 1.0); put(timp(hz('B1'), 0.85), 29.58, 1.0); put(cymbal(0.22, 2.4), 29.58, 1.0)
put(strings(['B1'], 1.9, 0.25, 0.05, 0.8, 400), 29.58, 1.0)
# J. 29.58 - 31.45: 'between two nations': the deck: a held low drone, timpani pulses, quieting
put(pad(['B1', 'F#2'], 2.2, 0.25, 0.1, 0.8), 29.9, 1.0)
for at in (30.6, 31.0): put(timp(hz('F#1'), 0.35), at, 1.0)
# K. 31.45 - 35.2: 'here's the crazy part... not a single shot was fired': a drop; a lone celesta and harp; held high strings
put(rev_cymbal(0.6, 0.15), 31.0, 1.0)
put(strings(['D5', 'A5'], 3.6, 0.04, 1.0, 1.0, 4000), 31.6, 1.0, pan=0.2)
for at, nm in [(32.0, 'F#5'), (32.3, 'A5'), (33.0, 'D6'), (33.3, 'C#6'), (33.8, 'A5'), (34.36, 'B5'), (34.9, 'A5')]: put(celesta(hz(nm), 1.8, 0.14), at, 1.0, pan=0.3)
for at, nm in [(33.0, 'D3'), (34.36, 'G3')]: put(harp(hz(nm), 1.6, 0.18), at, 1.0, pan=-0.2)
# L. 35.2 - 39.0: peace: warm strings D - G - Bm - A; the handshake swells; 'peacefully'
seq = ['D', 'G', 'Bm', 'A']; L = (39.0 - 35.2) / 4
chords(seq, 35.2, L, 0.2, 'strings', 1500, 0.5, bass=0.5)
melody([(0, 'F#4', 1), (1, 'A4', 1), (2, 'D5', 2), (4, 'C#5', 1), (5, 'B4', 1), (6, 'A4', 2)], 35.3, 0.12, 'horn', pan=0.05)
put(swell_cym(1.2, 0.15), 35.5, 1.0); put(harp(hz('D4'), 1.6, 0.16), 36.6, 1.0); put(harp(hz('F#4'), 1.6, 0.14), 36.75, 1.0); put(harp(hz('A4'), 1.6, 0.13), 36.9, 1.0)
# M. 39.0 - 41.3: Berlin: a stately brass chorale in D, a clock in the room
for at, c, d in [(39.0, ['D3', 'A3', 'D4', 'F#4'], 0.95), (39.95, ['G2', 'D3', 'G3', 'B3'], 0.6), (40.55, ['A2', 'E3', 'G3', 'C#4'], 0.75)]:
    put(brass(c, d + 0.3, 0.16, 0.12, 0.4, 1300), at, 1.0); put(strings([up(c[0], -1)], d + 0.3, 0.12, 0.2, 0.4, 400), at, 1.0)
put(timp(hz('D2'), 0.35), 39.0, 1.0)
# N. 41.3 - 43.2: the award: a riser, then the full chord on 'United States' (42.16)
put(riser(0.85, 0.3, 300, 6000), 41.3, 1.0); put(strings(['A3', 'C#4', 'E4'], 0.9, 0.1, 0.4, 0.3, 1500), 41.3, 1.0)
put(brass(['D2', 'A2', 'D3', 'F#3', 'A3', 'D4'], 1.8, 0.28, 0.03, 1.2, 2000), 42.16, 1.0); put(timp(hz('D2'), 0.7), 42.16, 1.0); put(cymbal(0.15, 2.6), 42.16, 1.0)
put(strings(CH['D'] + ['A4', 'D5'], 1.4, 0.14, 0.05, 0.6, 1800), 42.16, 1.0); put(strings(['D2'], 1.4, 0.13, 0.05, 0.6, 400), 42.16, 1.0)
melody([(0, 'A4', 0.5), (0.5, 'D5', 0.5), (1, 'F#5', 1)], 42.2, 0.12, 'fife', pan=-0.1)
# O. 43.2 - 45.86: the question: a tiptoe pizzicato and bassoon, rising, on hold before the answer
for j, (b, nm) in enumerate([(0, 'D3'), (0.5, 'F#3'), (1, 'A3'), (1.5, 'F#3'), (2, 'B3'), (2.5, 'G3'), (3, 'C#4'), (3.5, 'A3')]): put(pizz(hz(nm), 0.18), 43.3 + b * BEAT, 1.0, pan=0.2 * (-1) ** j)
for j, b in enumerate([0, 1, 2, 3]): put(bassoon(hz(['D2', 'G2', 'A2', 'A2'][j]), 0.2, 0.16), 43.3 + b * BEAT, 1.0)
put(strings(['A3', 'E4', 'G4'], 1.3, 0.06, 0.8, 0.2, 2500, 0.02), 44.6, 1.0, pan=0.2); put(woodblock(0.18, 1400), 45.55, 1.0); put(woodblock(0.14, 1100), 45.7, 1.0)
# P. after 'The pig.': a tuba 'bwomp-bwomp' and the fife tune once more, settling in D
put(tuba(hz('A1'), 0.3, 0.45), 46.75, 1.0); put(tuba(hz('D1'), 0.7, 0.5), 47.05, 1.0)
melody(TUNE_END, 47.2, 0.13, 'fife', pan=-0.1, beat=BEAT / 2)
put(strings(CH['D'] + ['A4'], 1.6, 0.16, 0.3, 1.2, 1400), 47.4, 1.0); put(strings(['D2'], 1.6, 0.14, 0.3, 1.2, 400), 47.4, 1.0)
put(snare(0.12, 1), 47.2, 1.0); put(snare(0.08, 2), 47.35, 1.0); put(snare(0.16, 3), 47.7, 1.0); put(bass_drum(0.25), 47.7, 1.0)
music = reverb(music, 2.2, 0.26, seed=11)

# ================= AMBIENCE (per scene, crossfaded at the cuts) =================
amb = np.zeros((2, N)); t_all = tt(N); F = 0.25
def span_env(a, b, v=1.0):
    p = [(a, v)] if a <= 0 else [(a, 0), (a + F, v)]
    p += [(b, v), (b + F, 0)] if b < DUR else [(DUR, v)]
    return env_pts(p)
def bed(x_st, spans, gain): amb[:] += x_st * sum(span_env(a, b, 1.0) * v for a, b, v in spans) * gain
BR = np.stack([breeze(DUR, 101), breeze(DUR, 102)])
bed(BR, [(0, 11.1, 0.8), (11.1, 15.0, 0.9), (21.6, 23.5, 0.8), (23.5, 25.95, 1.0), (25.95, 28.65, 0.9), (31.45, 35.2, 0.9), (35.2, 39.0, 0.7), (43.2, DUR, 0.6)], 0.012)
WV = np.stack([waves(DUR, 1.0, 6.25, 5), waves(DUR, 1.0, 7.1, 6, phase=1.3)])
bed(WV, [(2.95, 5.35, 0.5), (21.6, 23.5, 0.9), (23.5, 25.95, 1.0), (28.65, 31.45, 0.8), (35.2, 39.0, 0.35)], 0.016)
birds = np.zeros(N)
for at in [0.4, 1.9, 5.6, 6.8, 8.2, 11.4, 12.6, 13.6, 26.2, 27.6, 35.6, 37.2, 38.4]:
    b = lark(0.6, 0.9, int(at * 10)); i = int(at * SR); birds[i:i + len(b)] += b * 0.35
amb += pan_st(birds, 0.35) * 0.006
gulls = np.zeros(N)
for at in [3.4, 4.6, 22.1, 22.9, 29.2, 30.4, 36.2]: b = gull(0.7, 0.45); i = int(at * SR); gulls[i:i + len(b)] += b
amb += pan_st(gulls, -0.35) * 0.004
room = np.stack([norm(filt(nz(N), 80, 600)), norm(filt(nz(N), 80, 600))]); bed(room, [(39.0, 41.3, 1.0)], 0.006)
clock = np.zeros(N)
for at in np.arange(39.1, 41.3, 0.5): b = clock_tick(0.6 if int(at * 2) % 2 else 0.45); i = int(at * SR); clock[i:i + len(b)] += b
amb += pan_st(clock, -0.45) * 0.005
CR = np.stack([crickets(DUR, 1.0, 2), crickets(DUR, 1.0, 3, 4700)]); bed(CR, [(43.2, DUR, 1.0)], 0.004)
mapr = np.stack([norm(filt(nz(N), 60, 400)), norm(filt(nz(N), 60, 400))]); bed(mapr, [(15.0, 21.6, 1.0), (41.3, 43.2, 1.0)], 0.004)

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
fo = int(1.0 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
sc = 0.89 / pk
np.savez('stems.npz', music=(music * music_g * (1 - 0.38 * duckv) * sc).astype(np.float32), fx=(fx.y * (1 - 0.45 * duckv) * sc).astype(np.float32), amb=(amb * sc).astype(np.float32), voice=(voice * 0.95 * sc).astype(np.float32))
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')

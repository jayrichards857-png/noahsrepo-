# ================= THE REPUBLIC OF MOLOSSIA (Nevada, since 1977): score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is an original, tongue-in-cheek patriotic march in B-flat at 116 bpm ("The Molossia March"): oom-pah tuba,
# snare and bass drum, brass off-beat chords, a fife-and-glockenspiel tune. A snare roll and a bugle-style call open it at
# dawn; the march kicks in for the "military"; "war" gets a mock-serious G-minor stab; the aerial opens into broad horns;
# the list of national trappings rides a full march with a hit on every item; "crazier" stops the band for a ticking
# build; the war with East Germany turns the tune minor over low tremolo strings and a muffled military snare; Berlin 1990
# swells bittersweet with the fireworks; the 1983 flashback is a muffled, lo-fi music box; "not recognized" is a cheeky
# tuba walk with a deflating trombone fall; the tour brings back a light fife march; "Imagine..." builds on a snare roll
# to a full brass chord on "border"; the title ends on a big march cadence.
# Sound effects follow the scene's own numbers (the hoist's hand-over-hand rhythm, salutes, walk strides, the stamp hit,
# the mailbox door and flag, the firework burst times, the car's deceleration) and the overlay's events (events.json).
BEAT = 60 / 116
BAR = 4 * BEAT
HIP = 0.74
def hsh(i, k=0):
    h = np.sin(i * 127.1 + k * 311.7 + 0.5) * 43758.5453; return h - np.floor(h)
def ease(k): k = np.clip(k, 0, 1); return k * k * (3 - 2 * k)
def rngd(t, a, b): return np.clip((t - a) / (b - a), 0, 1)
STR = lambda k: 2 * HIP * np.sin(0.48 * k)

# ---------------- SFX for this short ----------------
def tick(vel=1.0):
    n = int(0.03 * SR); t = tt(n); x = np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 260) + 0.4 * filt(nz(n), 3000, 9000) * np.exp(-t * 400)
    return vel * norm(x)
def wind(dur, seed=10, gust=0.2, lo=80, hi=1400):
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    k = max(4, int(dur * gust)); lfo = np.interp(t, np.linspace(0, dur, k + 2), r.uniform(0.25, 1, k + 2))
    return norm(filt(r.standard_normal(n), lo, hi) * lfo + 0.3 * filt(r.standard_normal(n), 2000, 6000) * lfo ** 2)
def roomtone(dur, seed=20):   # a quiet office: a little air-con rumble and a faint fridge-like hum
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    return norm(filt(r.standard_normal(n), 40, 400) + 0.08 * np.sin(2 * np.pi * 120 * t) + 0.05 * filt(r.standard_normal(n), 1500, 4000))
def rope_pull(vel=1.0, seed=1, dur=0.55):   # a halyard hauled through the pulley: a rope zip and a little sheave squeak
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); k = t / dur
    x = filt(r.standard_normal(n), 1200, 6000) * np.sin(np.pi * k) ** 1.5 * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * t) ** 2)
    f = 1900 * (1 + 0.15 * k); x += 0.25 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * k) ** 4
    return vel * norm(x)
def ting(vel=1.0, f=2250, seed=2):   # a halyard clip tapping the hollow steel pole
    r = np.random.default_rng(seed); n = int(1.0 * SR); t = tt(n)
    x = sum(a * np.sin(2 * np.pi * f * m * r.uniform(0.995, 1.005) * t) * np.exp(-t * d) for m, a, d in [(1, 1, 6), (2.76, 0.5, 9), (5.4, 0.25, 14)])
    return vel * norm(x + 0.3 * filt(r.standard_normal(n), 3000, 9000) * np.exp(-t * 300))
def swish(vel=1.0, dur=0.22, seed=3):   # a sleeve swinging up (a salute)
    r = np.random.default_rng(seed); n = int(dur * SR); k = tt(n) / dur
    return vel * norm(filt(r.standard_normal(n), 600, 5000) * np.sin(np.pi * k) ** 2)
def heel(vel=1.0, seed=4):   # boot heels snapping together
    r = np.random.default_rng(seed); n = int(0.15 * SR); t = tt(n)
    return vel * norm(filt(r.standard_normal(n), 400, 5000) * np.exp(-t * 90) + 0.6 * np.sin(2 * np.pi * 150 * t) * np.exp(-t * 50))
def scratch(dur, vel=1.0, seed=5):   # a ballpoint pen writing: short scratchy strokes
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    gate = np.clip(np.sin(2 * np.pi * 7 / (2 * np.pi) * 2 * np.pi * t / 1.0 * 1.1) * 1.4 + 0.3, 0, 1) * (0.6 + 0.4 * (np.sin(2 * np.pi * 3.1 / (2 * np.pi) * t * 2 * np.pi) > -0.6))
    return vel * norm(filt(r.standard_normal(n), 2500, 9000) * gate * (0.7 + 0.3 * r.random(n)))
def coin(vel=1.0, seed=6):   # a coin dropped on a stack
    r = np.random.default_rng(seed); n = int(0.35 * SR); t = tt(n); f = r.uniform(3800, 5200)
    x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for m, a, d in [(1, 1, 22), (1.48, 0.6, 30), (2.3, 0.3, 40)])
    return vel * norm(x + 0.5 * filt(r.standard_normal(n), 3000, 10000) * np.exp(-t * 250))
def stamp_hit(vel=1.0):   # a rubber stamp slammed on a passport on a wooden counter
    n = int(0.45 * SR); t = tt(n)
    x = np.sin(2 * np.pi * np.cumsum(120 * (1 + 0.9 * np.exp(-t * 40))) / SR) * np.exp(-t * 22) + 0.6 * filt(nz(n), 200, 3000) * np.exp(-t * 45)
    x += 0.25 * np.sin(2 * np.pi * 460 * t) * np.exp(-t * 30)   # the counter's knock
    return vel * norm(x) * np.minimum(1, t / 0.001)
def sizzle(dur, vel=1.0, seed=7):   # burgers on a grill
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = filt(r.standard_normal(n), 3000, 11000) * (0.7 + 0.3 * r.random(n) ** 3)
    x *= (0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * t)); return vel * norm(x + 0.5 * crackle(dur, 1.0, 30, seed + 1))
def claps(dur, vel=1.0, seed=8, people=5):   # a small group applauding
    r = np.random.default_rng(seed); n = int(dur * SR); x = np.zeros(n); m = int(0.03 * SR); g = np.exp(-tt(m) * 160)
    for p in range(people):
        rate = r.uniform(3.6, 5.2); at = r.uniform(0, 0.25)
        while at < dur - 0.05:
            i = int(at * SR); x[i:i + m] += r.uniform(0.5, 1) * filt(r.standard_normal(m), 700, 5000) * g; at += 1 / rate * r.uniform(0.9, 1.1)
    return vel * norm(x) * np.minimum(1, tt(n) / 0.05) * np.minimum(1, (dur - tt(n)) / 0.4)
def cheer(dur, vel=1.0, seed=9):   # a few people going "hey!" / "woo!": voiced vowels with a falling-rising glide
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for v in range(4):
        f0 = r.uniform(170, 320); at = r.uniform(0, 0.2); L = int(r.uniform(0.45, 0.8) * SR); i = int(at * SR); tm = tt(L)
        f = f0 * (1 + 0.35 * np.sin(np.pi * tm / (L / SR))); ph = np.cumsum(f) / SR; src = sum(np.sin(2 * np.pi * h * ph) / h for h in range(1, 12))
        y = filt(src, 300, 3200) * np.sin(np.pi * tm / (L / SR)) ** 0.7; L2 = min(L, n - i); x[i:i + L2] += y[:L2] * r.uniform(0.6, 1)
    return vel * norm(x + 0.3 * filt(r.standard_normal(n), 500, 3000) * np.exp(-t * 3))
def whistle_up(dur=0.7, vel=1.0, seed=10):   # a firework shell climbing: a rising whistle
    r = np.random.default_rng(seed); n = int(dur * SR); k = tt(n) / dur; f = 900 + 1700 * k
    return vel * norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.3 + 0.7 * k) * np.minimum(1, (1 - k) * 20) + 0.3 * filt(r.standard_normal(n), 2000, 7000) * k)
def fw_bang(vel=1.0, seed=11):   # a shell bursting: a deep thump, a crack and a sparkling crackle tail
    r = np.random.default_rng(seed); n = int(2.2 * SR); t = tt(n)
    x = np.sin(2 * np.pi * np.cumsum(70 * (1 + 1.5 * np.exp(-t * 20))) / SR) * np.exp(-t * 4) + 0.8 * filt(r.standard_normal(n), 300, 6000) * np.exp(-t * 18)
    for _ in range(70):
        i = int(r.uniform(0.25, 1.9) * SR); m = int(0.008 * SR); x[i:i + m] += r.uniform(0.05, 0.25) * filt(r.standard_normal(m), 3000, 10000) * np.exp(-tt(m) * 500)
    return vel * norm(x) * np.minimum(1, t / 0.002)
def twostroke(dur, vel=1.0, seed=12, rate=32):   # a little two-stroke car idling: a buzzy, rattly putter
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); ph = rate * t + 0.02 * np.cumsum(r.standard_normal(n)) / SR * 40
    pulses = np.maximum(0, np.sin(2 * np.pi * ph)) ** 6
    return vel * norm(filt(pulses + 0.25 * r.standard_normal(n), 60, 2200) + 0.25 * filt(r.standard_normal(n), 2000, 5000) * pulses)
def radio(dur, vel=1.0, seed=13):   # a field radio: squelch, then band-limited garble with syllable rhythm
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = filt(r.standard_normal(n), 500, 2800) * (0.4 + 0.6 * (np.sin(2 * np.pi * 4.3 * t + 3 * np.sin(2 * np.pi * 1.1 * t)) > 0.1))
    x *= (0.6 + 0.4 * np.sin(2 * np.pi * 180 * t)); sq = int(0.12 * SR); x[:sq] = filt(r.standard_normal(sq), 1500, 6000) * 1.4; x[-sq:] = filt(r.standard_normal(sq), 1500, 6000) * 1.2
    return vel * norm(x)
def owl(vel=1.0):   # a tawny-style hoot (two soft notes)
    x = np.zeros(int(1.2 * SR))
    for at, d, f in [(0.0, 0.35, 420), (0.55, 0.55, 400)]:
        n = int(d * SR); t = tt(n); y = np.sin(2 * np.pi * np.cumsum(f * (1 - 0.06 * t / d)) / SR) * np.sin(np.pi * t / d) ** 1.5; i = int(at * SR); x[i:i + n] += y
    return vel * norm(filt(x + 0.05 * nz(len(x)), 200, 1600))
def creak(dur=0.3, vel=1.0, f=420, seed=14):   # a small metal hinge creaking
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); k = t / dur
    pulses = np.zeros(n); at = 0.0
    while at < dur: pulses[int(at * SR)] = 1; at += 1 / (f * (0.7 + 0.6 * at / dur) * 0.12) * r.uniform(0.8, 1.2)
    return vel * norm(filt(pulses, 300, 4000) * np.sin(np.pi * k))
def clank(vel=1.0, seed=15, f=780):   # the mailbox door shutting: a tinny sheet-metal clank
    r = np.random.default_rng(seed); n = int(0.5 * SR); t = tt(n)
    x = sum(a * np.sin(2 * np.pi * f * m * r.uniform(0.98, 1.02) * t) * np.exp(-t * d) for m, a, d in [(1, 1, 14), (1.63, 0.7, 18), (2.9, 0.5, 24), (4.1, 0.3, 30)])
    return vel * norm(x + 0.8 * filt(r.standard_normal(n), 500, 6000) * np.exp(-t * 70)) * np.minimum(1, t / 0.001)
def boing(vel=1.0):   # the mailbox's little red flag springing up
    n = int(0.35 * SR); t = tt(n); f = 520 * (1 + 0.25 * np.exp(-t * 10) * np.sin(2 * np.pi * 14 * t))
    return vel * norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) + 0.3 * clank(1.0, 16, 1400)[:n] * 0.4)
def chuff(vel=1.0, seed=17):   # a garden steam engine's exhaust beat
    r = np.random.default_rng(seed); n = int(0.18 * SR); t = tt(n)
    return vel * norm(filt(r.standard_normal(n), 400, 5000) * np.exp(-t * 22) * np.minimum(1, t / 0.01))
def toot(dur=0.5, vel=1.0):   # a small steam whistle: a breathy chord
    n = int(dur * SR); t = tt(n); x = sum(np.sin(2 * np.pi * f * t) for f in (880, 1108, 1320)) + 0.6 * filt(nz(n), 800, 3000)
    return vel * norm(x) * np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.08)
def engine(dur, rpm_pts, vel=1.0, seed=18):   # an SUV petrol V6: firing harmonics that follow the revs, intake rush
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); rpm = env_pts(rpm_pts, n); f = rpm / 60 * 3
    ph = np.cumsum(f) / SR; x = sum(a * np.sin(2 * np.pi * h * ph + h) for h, a in [(1, 1), (2, 0.5), (3, 0.3), (0.5, 0.6)])
    x = filt(x + 0.3 * filt(r.standard_normal(n), 80, 600), 30, 1500) + 0.15 * filt(r.standard_normal(n), 500, 3000) * (rpm / rpm.max())
    return vel * norm(x)
def tyres(dur, speed_pts, gravel_from, vel=1.0, seed=19):   # tyre roar on asphalt, then crunching gravel, both following the speed
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); sp = env_pts(speed_pts, n); g = np.clip((t - gravel_from) / 0.4, 0, 1)
    asph = filt(r.standard_normal(n), 150, 2500) * (1 - g); grav = pebbles(dur, 1.0, 600, seed + 1) * g
    return vel * norm((asph + 1.4 * grav) * (sp / max(1e-6, sp.max())) ** 0.8)
def brake(vel=1.0, dur=0.4):   # a short brake squeal
    n = int(dur * SR); t = tt(n); f = 2300 * (1 + 0.03 * np.sin(2 * np.pi * 9 * t))
    return vel * norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / dur) ** 2 + 0.3 * filt(nz(n), 1500, 6000) * np.sin(np.pi * t / dur))
def walk_steps(t0, speed, stride, a, b, off=0.0):   # footfalls of a walker who started (phase 0) at t0
    out = []; n = 1
    while True:
        at = t0 + n * stride / speed + off; n += 1
        if at > b: break
        if at >= a: out.append(at)
    return out

fx = Bus()
# ---- 1. hook (0 - 3.85): hand-over-hand hoisting; a hand tops out every pi / 2.6 s from 0.604 ----
at = np.pi / 2 / 2.6; j = 0
while at < 3.7:
    if at > 0.2: fx.add(rope_pull(0.8, 20 + j), at, 0.016, pan=0.15)
    at += np.pi / 2.6; j += 1
for k, at in enumerate([1.15, 2.6]): fx.add(ting(0.5, 2250 + 40 * k, 30 + k), at, 0.004, pan=0.15)
fx.add(flap(3.4, 0.6, 14), 0.4, 0.004, pan=0.1)
# ---- 2. mil (3.85 - 5.95): the president salutes (4.0), the guards (5.05) ----
fx.add(swish(0.8, 0.3, 40), 3.98, 0.018); fx.add(heel(0.7, 41), 3.92, 0.012)
for k, pn in enumerate([-0.35, 0.35]): fx.add(swish(0.7, 0.28, 42 + k), 5.03 + 0.02 * k, 0.015, pan=pn); fx.add(heel(0.8, 44 + k), 5.0 + 0.03 * k, 0.018, pan=pn)
fx.add(flap(2.1, 0.6, 12), 3.85, 0.009, pan=-0.1)
# ---- 3. war (5.95 - 8.8): a sleeve as he points (6.3) ----
fx.add(swish(0.6, 0.35, 46), 6.28, 0.01, pan=0.2)
# ---- 6. runs (18.25 - 21.0): the chair creaks, the pen scratches across the decree ----
fx.add(creak(0.35, 0.5, 300, 47), 18.3, 0.0075, pan=0.1); fx.add(scratch(2.6, 1.0, 48), 18.4, 0.015, pan=0.05)
# ---- 7. flag (21.0 - 22.35): the big flag cracking in the wind ----
fx.add(flap(1.4, 1.0, 16), 21.0, 0.0128, pan=0.2); fx.add(wind(1.4, 49, 2, 100, 2000), 21.0, 0.0096)
# ---- 8. money (22.35 - 23.15): coins chinking onto the stacks, notes shuffled ----
for k, at in enumerate([22.42, 22.55, 22.63, 22.78]): fx.add(coin(0.6, 50 + k), at, 0.014, pan=0.2 - 0.1 * k)
fx.add(paper(0.5, 0.3), 22.85, 0.016)
# ---- 9. passport (23.15 - 24.05): the stamp rises, slams down at 23.5, lifts away ----
fx.add(swish(0.4, 0.18, 54), 23.22, 0.003); fx.add(stamp_hit(1.0), 23.5, 0.03, pan=0.05); fx.add(paper(0.3, 0.12), 23.52, 0.003)
# ---- 10. gov (24.05 - 24.75): the flag over Government House ----
fx.add(flap(0.8, 0.6, 12), 24.05, 0.005)
# ---- 11. holiday (24.75 - 26.85): the grill sizzles, the visitors applaud and cheer from 26.0 ----
fx.add(sizzle(2.15, 1.0, 55), 24.75, 0.01, pan=-0.35); fx.add(murmur(2.1, 1.0, 56, 4), 24.75, 0.00625, pan=0.2)
fx.add(claps(0.9, 1.0, 57, 3), 26.0, 0.0175, pan=0.15); fx.add(cheer(0.85, 1.0, 58), 26.02, 0.01, pan=0.2)
# ---- 13. warmap (29.45 - 33.3): the office at night (ambience below); a pencil line for the overlay's arc (events) ----
# ---- 14. berlin (33.3 - 36.35): fireworks (whistle 0.7 s before each burst), the crowd, a parked Trabant idling ----
for k, (t0, pn) in enumerate([(33.4, -0.5), (33.9, 0.3), (34.6, 0.6), (35.1, -0.15), (35.7, 0.4), (36.0, -0.6)]):
    if t0 - 0.7 > 33.3: fx.add(whistle_up(0.7, 0.6, 60 + k), t0 - 0.7, 0.0025, pan=pn)
    fx.add(fw_bang(1.0, 70 + k), t0 + 0.05, 0.022, pan=pn)
fx.add(murmur(3.1, 1.0, 80, 10), 33.3, 0.008); fx.add(cheer(0.9, 0.9, 81), 33.95, 0.004, pan=0.3); fx.add(cheer(0.9, 0.9, 82), 34.9, 0.004, pan=-0.2)
fx.add(twostroke(3.05, 1.0, 83), 33.3, 0.003, pan=-0.6)
# ---- 15. army (36.35 - 38.75): two soldiers walking on the forest floor; a radio; an owl ----
for wi, (pn, off) in enumerate([(0.2, 0.0), (-0.3, 0.17)]):
    for k, at in enumerate(walk_steps(36.35, 0.85, STR(0.6), 36.35, 38.75, off)): fx.add(footstep(0.6), at, 0.015, pan=pn); fx.add(rustle(0.12, 0.5, 200, 2000, 7000, 90 + k + 20 * wi), at, 0.005, pan=pn)
fx.add(radio(1.2, 1.0, 84), 37.1, 0.00875, pan=-0.35); fx.add(owl(0.8), 37.9, 0.005, pan=0.5)
# ---- 16. notrec (38.75 - 43.3): gravel steps to the mailbox (1.4 m/s, arrives 41.48); he turns; the door drops open (41.75 - 42.0),
#      the envelope slides in (42.35 - 42.6), the door shuts (42.72 - 42.95), the flag springs up (43.0 - 43.25) ----
for k, at in enumerate(walk_steps(38.75, 1.4, STR(0.75), 38.75, 41.43)): fx.add(crunch(0.7), at, 0.0154, pan=0.1)
fx.add(crunch(0.45), 41.60, 0.008, pan=0.1)   # the pivot to face the box
fx.add(creak(0.25, 0.7, 460, 85), 41.75, 0.0066, pan=0.2); fx.add(clank(0.35, 86, 700), 42.0, 0.0088, pan=0.2)
fx.add(swish(0.5, 0.25, 89), 42.0, 0.006, pan=0.15); fx.add(paper(0.7, 0.3), 42.33, 0.0088, pan=0.2)
fx.add(creak(0.23, 0.6, 500, 87), 42.72, 0.0055, pan=0.2); fx.add(clank(1.0, 88, 760), 42.95, 0.022, pan=0.2)
fx.add(boing(0.8), 43.02, 0.0088, pan=0.2)
# ---- 17. tour (43.3 - 46.85): four walkers on the gravel; the garden engine chuffs along; a toot ----
for wi, off in enumerate([0.0, 0.11, 0.29, 0.4]):
    for at in walk_steps(43.3, 0.85, STR(0.6), 43.3, 46.85, off): fx.add(crunch(0.45), at, 0.0105, pan=0.1 * wi - 0.15)
for k, at in enumerate(np.arange(43.35, 46.85, 0.27)): fx.add(chuff(0.4 + 0.2 * (k % 2), 100 + k), at, 0.0075, pan=-0.4)
fx.add(toot(0.35, 0.8), 44.05, 0.0105, pan=-0.4); fx.add(toot(0.55, 0.8), 44.5, 0.0105, pan=-0.4); fx.add(murmur(3.5, 1.0, 101, 3), 43.3, 0.0045)
# ---- 18. drive (46.85 - 51.75): the SUV decelerates linearly to rest at 51.3 (on gravel from ~49.6), brakes, idles ----
fx.add(engine(4.9, [(0, 2600), (2.5, 1900), (4.2, 900), (4.9, 800)], 1.0, 102), 46.85, 0.012, pan=-0.2)
fx.add(tyres(4.5, [(0, 1.0), (4.45, 0.0), (4.5, 0.0)], 2.73, 1.0, 103), 46.85, 0.012, pan=-0.1)
fx.add(brake(0.5, 0.45), 50.95, 0.0025, pan=0.0)
# ---- 19. title: the engine's last idle tails into the end card ----
fx.add(engine(0.8, [(0, 800), (0.8, 1140)], 0.6, 104) * np.linspace(1, 0, int(0.8 * SR)), 51.75, 0.006)
# ---- overlay events ----
EV = json.load(open('events.json'))
for e in EV:
    k, at = e['kind'], e['t']
    if at > DUR: continue
    if k == 'title': fx.add(boom(2.2, 0.6, 46, 28), at, 0.04)
    elif k == 'hdr' and at > 1.0: fx.add(whoosh(0.35, 0.8), at - 0.18, 0.006)
    elif k == 'tick': fx.add(tick(0.4 if e.get('soft') else 0.7), at, 0.004 if e.get('soft') else 0.008, pan=-0.4)
    elif k in ('chip', 'card'): fx.add(paper(0.6, 0.25), at, 0.005)
    elif k == 'inset': fx.add(whoosh(0.4, 0.7), at - 0.1, 0.005)
    elif k == 'arc': fx.add(riser(1.75, 0.4, 600, 3000), at, 0.004)
    elif k == 'end': fx.add(paper(0.7, 0.4), at - 0.1, 0.008)
    elif k == 'big': fx.add(boom(3.0, 0.6, 44, 26), at, 0.035)
fx.y = reverb(fx.y, 1.1, 0.12, seed=7)

# ================= MUSIC =================
music = np.zeros((2, N))
def put(x, at, gain=1.0, pan=0.0, bus=None):
    bus = music if bus is None else bus
    i = int(round(at * SR)); st = pan_st(x, pan) if x.ndim == 1 else x
    if i < 0: st = st[:, -i:]; i = 0
    L = min(st.shape[1], N - i)
    if L > 0: bus[:, i:i + L] += gain * st[:, :L]
def snare(vel=1.0, dur=0.2, seed=None):
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    x = 0.9 * filt(r.standard_normal(n), 1500, 9000) * np.exp(-t * 28) + 0.6 * np.sin(2 * np.pi * np.cumsum(200 * (1 + 0.3 * np.exp(-t * 60))) / SR) * np.exp(-t * 35)
    return vel * norm(x) * np.minimum(1, t / 0.0008)
def bdrum(vel=1.0):
    n = int(0.6 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(52 * (1 + 1.2 * np.exp(-t * 30))) / SR) * np.exp(-t * 7) + 0.2 * filt(nz(n), 50, 400) * np.exp(-t * 30))
def roll(dur, v0, v1, rate=26, seed=0):
    n = int((dur + 0.3) * SR); x = np.zeros(n); at = 0.0; j = 0
    while at < dur:
        v = v0 + (v1 - v0) * at / dur; s = snare(v * (0.75 + 0.25 * hsh(j, seed)), 0.12, seed * 1000 + j); i = int(at * SR); x[i:i + len(s)] += s[:n - i]; at += 1 / rate; j += 1
    return x
def tuba(nm, dur, vel=0.3): return brass([nm], dur, vel, 0.02, 0.12, 750, 0.0)
def fife(f, dur, vel=0.2):
    n = int((dur + 0.15) * SR); t = tt(n); vib = 1 + 0.006 * np.sin(2 * np.pi * 5.6 * t) * np.minimum(1, t / 0.2); ph = np.cumsum(f * vib) / SR
    x = np.sin(2 * np.pi * ph) + 0.18 * np.sin(4 * np.pi * ph) + 0.06 * np.sin(6 * np.pi * ph) + 0.08 * filt(nz(n), 2000, 7000)
    e = np.minimum(1, t / 0.025) * np.clip((dur + 0.15 - t) / 0.15, 0, 1); return vel * norm(x) * e
def stab(notes, vel=0.2, dur=0.2, bright=2400): return brass(notes, dur, vel, 0.01, 0.08, bright, 0.0)
CH = {'Bb': ['Bb2', 'F3', 'Bb3', 'D4'], 'F': ['F2', 'C3', 'F3', 'A3'], 'Eb': ['Eb2', 'Bb2', 'Eb3', 'G3'], 'Gm': ['G2', 'D3', 'G3', 'Bb3'],
      'Cm': ['C3', 'G3', 'C4', 'Eb4'], 'D': ['D2', 'A2', 'D3', 'F#3'], 'F7': ['F2', 'C3', 'Eb3', 'A3'], 'Bb/D': ['D3', 'F3', 'Bb3', 'D4'], 'Ab': ['Ab2', 'Eb3', 'Ab3', 'C4']}
ROOT = {'Bb': ('Bb1', 'F2'), 'F': ('F1', 'C2'), 'Eb': ('Eb2', 'Bb1'), 'Gm': ('G1', 'D2'), 'Cm': ('C2', 'G1'), 'D': ('D2', 'A1'), 'F7': ('F1', 'C2'), 'Bb/D': ('D2', 'F2'), 'Ab': ('Ab1', 'Eb2')}
# the march tune (original): two 8-beat phrases
TUNE_A = [(0, 'F4', .5), (.5, 'Bb4', .5), (1, 'D5', .5), (1.5, 'F5', .5), (2, 'Eb5', .75), (2.75, 'D5', .25), (3, 'C5', 1), (4, 'D5', .5), (4.5, 'Eb5', .5), (5, 'F5', .5), (5.5, 'G5', .5), (6, 'F5', 1), (7, 'Bb4', 1)]
TUNE_B = [(0, 'G5', .5), (.5, 'F5', .5), (1, 'Eb5', .5), (1.5, 'D5', .5), (2, 'C5', .75), (2.75, 'Bb4', .25), (3, 'A4', 1), (4, 'Bb4', .5), (4.5, 'C5', .5), (5, 'D5', .5), (5.5, 'Eb5', .5), (6, 'D5', .5), (6.5, 'C5', .5), (7, 'Bb4', 1)]
TUNE_M = [(0, 'D4', .5), (.5, 'G4', .5), (1, 'Bb4', .5), (1.5, 'D5', .5), (2, 'C5', .75), (2.75, 'Bb4', .25), (3, 'A4', 1), (4, 'Bb4', .5), (4.5, 'A4', .5), (5, 'G4', .5), (5.5, 'F#4', .5), (6, 'G4', 2)]   # the tune turned minor
def tune(t0, notes, inst='fife', vel=0.2, semis=0, beat=BEAT, pan=0.0, upto=99, bus=None):
    for b, nm, d in notes:
        if b >= upto: break
        f = hz(nm) * 2 ** (semis / 12); D = d * beat
        x = fife(f, D * 0.92, vel) if inst == 'fife' else glock(f, 1.0, vel) if inst == 'glock' else horn(f, D + 0.15, vel) if inst == 'horn' else celesta(f, 1.4, vel) if inst == 'celesta' else pizz(f, vel) if inst == 'pizz' else brass([f], D * 0.9, vel, 0.02, 0.15, 2600)
        put(x, t0 + b * beat, 1.0, pan, bus)
def oompah(t0, chd, beats=4, vel=1.0, beat=BEAT, chords=True, bus=None, pizzb=False):
    lo, hi = ROOT[chd]
    for b in range(beats):
        at = t0 + b * beat
        if b % 2 == 0: put(pizz(hz(lo if b % 4 == 0 else hi), 0.45 * vel, 0.5) if pizzb else tuba(lo if b % 4 == 0 else hi, beat * 0.55, 0.32 * vel), at, 1.0, -0.1, bus)
        elif chords: put(stab(CH[chd][1:], 0.12 * vel, beat * 0.4), at, 1.0, 0.15, bus)
def drums(t0, beats, vel=1.0, beat=BEAT, bd=True, bus=None, seed=0):
    for b in range(beats):
        at = t0 + b * beat
        if bd and b % 2 == 0: put(bdrum(0.5 * vel), at, 1.0, 0.0, bus)
        put(snare(0.22 * vel * (1.0 if b % 2 else 0.6), 0.18, seed * 100 + b), at, 1.0, 0.1, bus)
        if b % 2 == 1: put(snare(0.13 * vel, 0.12, seed * 100 + b + 50), at + beat * 0.5, 1.0, 0.1, bus)
        if b % 4 == 3: put(snare(0.1 * vel, 0.1, seed * 100 + b + 70), at + beat * 0.75, 1.0, 0.1, bus)
def march(t0, prog, vel=1.0, beat=BEAT, t1=None, drum=True, chords=True, pizzb=False, seed=0):
    for i, chd in enumerate(prog):
        at = t0 + i * 4 * beat
        if t1 is not None and at >= t1 - 0.05: break
        beats = 4 if t1 is None else max(1, min(4, int(round((t1 - at) / beat))))
        oompah(at, chd, beats, vel, beat, chords, pizzb=pizzb)
        if drum: drums(at, beats, vel, beat, seed=seed + i)
# A. hook 0 - 3.85: a snare roll builds under a bugle-style call; the title boom comes from the events
put(roll(3.5, 0.05, 0.4, 24, 1), 0.3, 1.0, 0.1); put(pad(['Bb1', 'F2', 'Bb2'], 3.9, 0.16, 0.8, 0.4), 0.0, 1.0)
for at, nm, d in [(0.55, 'F4', 0.28), (0.85, 'F4', 0.14), (1.0, 'Bb4', 0.5), (1.55, 'D5', 0.5), (2.1, 'F5', 1.5)]: put(horn(hz(nm), d, 0.2), at, 1.0, 0.1)
put(strings(['Bb3', 'D4', 'F4'], 1.8, 0.1, 0.3, 0.5, 2200), 2.1, 1.0)
# B. mil 3.85 - 5.95: the march kicks in on a crash; the tune's first half on brass
put(cymbal(0.4, 1.8), 3.85, 1.0, 0.2); march(3.85, ['Bb'], 1.0, t1=5.95, seed=1); tune(3.85, TUNE_A, 'brass', 0.17, 0, upto=4, pan=0.1)
# C. war 5.95 - 8.8: mock-serious: a G-minor brass and timpani stab on "war" (6.78), a sneaky pizzicato line, a quiet military snare
put(stab(CH['Gm'] + ['D4'], 0.22, 0.6, 1800), 6.78, 1.0); put(timp(hz('G1'), 0.8, 1.6), 6.78, 1.0); put(bdrum(0.6), 6.78, 1.0)
for j, nm in enumerate(['D4', 'C#4', 'D4', 'Bb3', 'G3', 'A3', 'Bb3', 'A3', 'G3', 'F#3']): put(pizz(hz(nm), 0.3, 0.4), 7.35 + j * BEAT / 2, 1.0, 0.2)
for b in range(int((8.75 - 6.0) / (BEAT / 2))): put(snare(0.07 if b % 4 else 0.11, 0.1, 500 + b), 6.0 + b * BEAT / 2, 1.0, 0.25)
put(pad(['G2', 'D3'], 2.9, 0.12, 0.3, 0.5), 5.95, 1.0)
# D. nar1 8.8 - 13.75: a light oom-pah (pizzicato bass, glock on the off-beats); a flourish on "Kevin Baugh", a stab on "Molossia"
march(8.8, ['Bb', 'F', 'Bb'], 0.55, t1=13.7, drum=False, pizzb=True, seed=10)
for j, nm in enumerate(['Bb5', 'D6', 'F6']): put(glock(hz(nm), 1.0, 0.13), 9.46 + j * 0.09, 1.0, 0.25)
tune(10.0, TUNE_A, 'glock', 0.1, 0, upto=4, pan=0.25)
put(stab(CH['Bb'] + ['F4'], 0.17, 0.5), 12.48, 1.0); put(cymbal(0.25, 1.4), 12.48, 1.0, 0.2); put(bdrum(0.5), 12.48, 1.0)
# E. aerial 13.75 - 18.25: broad and warm: long chords on strings and horns, the tune slowed on horns, a harp sweep
for at, chd, d in [(13.75, 'Bb', 2.1), (15.85, 'Eb', 1.25), (17.1, 'F', 1.15)]:
    put(strings(CH[chd] + [CH[chd][2][:-1] + '4'], d + 0.7, 0.16, 0.5, 0.8, 1700), at, 1.0); put(strings([ROOT[chd][0]], d + 0.7, 0.16, 0.5, 0.8, 450), at, 1.0)
for j, nm in enumerate(['Bb3', 'D4', 'F4', 'Bb4', 'D5', 'F5', 'Bb5']): put(harp(hz(nm), 1.4, 0.2), 13.75 + j * 0.05, 1.0, 0.2)
tune(13.95, TUNE_A, 'horn', 0.14, 0, beat=BEAT * 1.4, pan=-0.1, upto=7); put(timp(hz('Bb1'), 0.4, 1.6), 13.75, 1.0)
put(roll(0.9, 0.05, 0.35, 26, 2), 17.35, 1.0, 0.1)
# F. "an actual nation" 18.25 - 26.85: the full march; a hit on each item of the list
PROG = ['Bb', 'F', 'Eb', 'Bb']
put(cymbal(0.4, 1.8), 18.25, 1.0, 0.2); march(18.25, PROG, 1.0, t1=26.5, seed=20)
tune(18.25, TUNE_A, 'fife', 0.15, 12 - 12, pan=0.2); tune(18.25, TUNE_A, 'glock', 0.07, 0, pan=-0.2)
tune(18.25 + 8 * BEAT, TUNE_B, 'brass', 0.14, 0, pan=0.1); tune(18.25 + 8 * BEAT, TUNE_B, 'fife', 0.08, 0, pan=0.2)
for at, kind in [(21.58, 'c'), (22.38, 'g'), (23.18, 't'), (24.08, 'c'), (25.62, 'C')]:
    if kind in 'cC': put(cymbal(0.22 if kind == 'c' else 0.35, 1.4), at, 1.0, 0.25)
    if kind == 'g': put(glock(hz('F6'), 1.0, 0.18), at, 1.0, 0.3); put(glock(hz('Bb6'), 1.0, 0.14), at + 0.08, 1.0, 0.3)
    if kind == 't': put(timp(hz('F1'), 0.5, 1.2), at, 1.0)
put(stab(CH['Bb'] + ['F4', 'Bb4'], 0.22, 0.35), 26.5, 1.0); put(bdrum(0.6), 26.5, 1.0); put(cymbal(0.3, 1.2), 26.5, 1.0, 0.2)
# G. nar2 26.85 - 29.45: stop-time: a ticking woodblock, a creeping chromatic pizzicato, a cymbal swell into the war
for j in range(int((29.4 - 27.0) / BEAT) + 1): put(woodblock(0.22 if j % 2 else 0.3, 1300 if j % 2 else 1000), 27.0 + j * BEAT, 1.0, 0.3)
for j, nm in enumerate(['D3', 'Eb3', 'E3', 'F3', 'F#3', 'G3', 'G#3', 'A3', 'A#3']): put(pizz(hz(nm), 0.28 + 0.02 * j, 0.4), 27.0 + j * BEAT / 2 * 1.2, 1.0, -0.15)
put(swell_cym(1.4, 0.35), 28.1, 1.0); put(riser(1.3, 0.2, 300, 3500), 28.15, 1.0)
# H. warmap 29.45 - 33.3: cold-war minor: low tremolo strings, a muffled military snare, the tune in G minor on low horn
put(strings(['G2', 'D3'], 3.9, 0.12, 0.2, 0.6, 900) * (0.7 + 0.3 * np.sin(2 * np.pi * 10 * tt(int(3.9 * SR)))), 29.45, 1.0)
put(timp(hz('G1'), 0.7, 1.6), 29.45, 1.0); put(boom(1.6, 0.3, 50, 30), 29.45, 1.0)
for b in range(int((33.2 - 29.6) / (BEAT / 2))): put(filt(snare(0.12 if b % 4 == 0 else 0.07, 0.12, 700 + b), None, 2500), 29.6 + b * BEAT / 2, 1.0, 0.2)
tune(29.75, TUNE_M, 'horn', 0.15, -12, beat=BEAT, pan=-0.1)
put(stab(CH['Gm'] + ['G3'], 0.2, 0.5, 1500), 31.48, 1.0); put(timp(hz('G1'), 0.6, 1.4), 31.48, 1.0)
put(stab(CH['D'] + ['A3'], 0.2, 0.7, 1500), 32.3, 1.0); put(timp(hz('D2'), 0.6, 1.4), 32.3, 1.0)
# I. berlin 33.3 - 36.35: bittersweet swell (E-flat, B-flat over D on "1990", C minor, then F suspended), celesta sparks with the bursts
for at, chd, d in [(33.3, 'Eb', 1.55), (34.86, 'Bb/D', 0.8), (35.66, 'Cm', 0.7)]:
    put(strings(CH[chd] + [CH[chd][1][:-1] + '4'], d + 0.6, 0.16, 0.25, 0.7, 1900), at, 1.0); put(strings([ROOT[chd][0]], d + 0.6, 0.15, 0.25, 0.7, 450), at, 1.0)
put(timp(hz('Bb1'), 0.6, 1.4), 34.86, 1.0); put(cymbal(0.25, 1.6), 34.86, 1.0, -0.2)
tune(33.35, TUNE_A, 'horn', 0.12, 0, beat=BEAT * 1.2, pan=0.1, upto=4)
for k, t0 in enumerate([33.4, 33.9, 34.6, 35.1, 35.7, 36.0]): put(celesta(hz(['Bb6', 'F6', 'D6', 'G6', 'Eb6', 'C6'][k]), 1.2, 0.12), t0 + 0.05, 1.0, 0.35 * np.sin(k * 2))
# J. army 36.35 - 38.75: the sepia flashback: a muffled, slowed music-box tune and a far-off drill snare
fl = np.zeros((2, N))
tune(36.4, TUNE_A, 'celesta', 0.16, 0, beat=BEAT * 1.25, upto=6, bus=fl); put(pad(['Bb2', 'F3', 'D4'], 2.5, 0.12, 0.3, 0.6), 36.35, 1.0, 0.0, fl)
for b in range(int((38.6 - 36.4) / (BEAT / 2))): put(snare(0.08 if b % 4 else 0.12, 0.1, 900 + b), 36.4 + b * BEAT / 2, 1.0, 0.4, fl)
fl = np.stack([filt(fl[0], 250, 2200, 2), filt(fl[1], 250, 2200, 2)]); music += fl * (0.9 + 0.1 * np.sin(2 * np.pi * 0.8 * tt(N)))   # a slow wobble, like an old tape
# K. notrec 38.75 - 43.3: a cheeky tuba walk with pizzicato and woodblock; a deflating trombone fall after "United States"
WALK = ['Bb1', 'D2', 'F2', 'G2', 'Ab2', 'G2', 'F2', 'D2']
for j in range(int((42.7 - 38.8) / (BEAT / 2))): put(tuba(WALK[j % 8], BEAT * 0.3, 0.3), 38.8 + j * BEAT / 2, 1.0, -0.15)
for j in range(int((42.7 - 38.8) / BEAT)): put(woodblock(0.18, 1200 if j % 2 else 900), 38.8 + j * BEAT, 1.0, 0.3); put(pizz(hz(['F4', 'Ab4'][j % 2]), 0.18, 0.3), 38.8 + j * BEAT + BEAT / 2, 1.0, 0.2)
n = int(0.75 * SR); t_ = tt(n); f = hz('F3') * 2 ** (-6 * (t_ / 0.75) ** 1.4 / 12); ph = np.cumsum(f) / SR
tb = filt(sum(np.sin(2 * np.pi * h * ph) / h for h in range(1, 14)), 80, 1400) * np.minimum(1, t_ / 0.04) * np.clip((0.75 - t_) / 0.2, 0, 1) * (0.8 + 0.2 * np.sin(2 * np.pi * 6 * t_))
put(0.14 * norm(tb), 42.98, 1.0, 0.15)   # "wah-waaah"
put(glock(hz('F6'), 1.0, 0.14), 43.12, 1.0, 0.3)   # the mailbox flag pops up
# L. tour 43.3 - 46.85: the march again, light: fife and pizzicato oom-pah, brushes
march(43.3, ['Bb', 'F'], 0.6, t1=46.8, drum=False, pizzb=True, seed=40)
for b in range(int((46.75 - 43.3) / (BEAT / 2))): put(brushes(0.2 if b % 2 else 0.12, 0.16), 43.3 + b * BEAT / 2, 1.0, 0.15)
tune(43.3, TUNE_A, 'fife', 0.12, 0, pan=0.2, upto=7)
# M. drive 46.85 - 51.75: "Imagine..." G minor to E-flat to F over a growing snare roll; a full brass chord on "border" (51.1)
for at, chd, d in [(46.85, 'Gm', 1.55), (48.4, 'Eb', 1.2), (49.6, 'F', 1.5)]:
    put(strings(CH[chd] + [CH[chd][2][:-1] + '4'], d + 0.5, 0.15, 0.4, 0.6, 1800), at, 1.0); put(strings([ROOT[chd][0]], d + 0.5, 0.15, 0.4, 0.6, 450), at, 1.0)
for j in range(int((51.0 - 46.9) / BEAT)): put(pizz(hz(['G3', 'D4', 'Bb3', 'D4'][j % 4]), 0.22, 0.4), 46.9 + j * BEAT, 1.0, 0.2)
put(roll(2.6, 0.04, 0.5, 26, 3), 48.45, 1.0, 0.1); put(swell_cym(1.5, 0.35), 49.6, 1.0)
put(brass(CH['Bb'] + ['F4', 'Bb4', 'D5'], 1.0, 0.3, 0.02, 0.5, 2600), 51.1, 1.0); put(bdrum(0.8), 51.1, 1.0); put(cymbal(0.45, 2.2), 51.1, 1.0, 0.2); put(timp(hz('Bb1'), 0.8, 1.8), 51.1, 1.0)
# N. title 51.75 - 53.6: the march tag and a final cadence (F7 - Bb) with a snare roll
march(51.75, ['F7'], 0.9, t1=52.55, seed=50); tune(51.75, TUNE_B[-4:], 'fife', 0.14, 0, pan=0.2)
for b, nm, d in TUNE_B[-4:]: put(brass([hz(nm) * 0.5], d * BEAT * 0.9, 0.13, 0.02, 0.15, 2400), 51.75 + (b - 6) * BEAT + 2 * BEAT, 1.0, -0.1)
put(roll(0.5, 0.15, 0.45, 28, 4), 52.05, 1.0, 0.1)
put(brass(CH['Bb'] + ['F4', 'Bb4'], 1.0, 0.28, 0.02, 0.6, 2400), 52.6, 1.0); put(strings(CH['Bb'] + ['D5'], 1.0, 0.16, 0.05, 0.6, 2000), 52.6, 1.0)
put(bdrum(0.8), 52.6, 1.0); put(cymbal(0.4, 1.6), 52.6, 1.0, 0.2); put(snare(0.35, 0.2, 999), 52.6, 1.0)
music = reverb(music, 1.8, 0.22, seed=11)

# ================= AMBIENCE (per scene, crossfaded at the cuts) =================
amb = np.zeros((2, N)); F = 0.2
def span_env(a, b, v=1.0):
    p = [(a, v)] if a <= 0 else [(a, 0), (a + F, v)]
    p += [(b, v), (b + F, 0)] if b < DUR else [(DUR, v)]
    return env_pts(p)
def bed(x_st, spans, gain): amb[:] += x_st * sum(span_env(a, b, 1.0) * v for a, b, v in spans) * gain
DES = np.stack([wind(DUR, 31), wind(DUR, 32)])   # the high desert: a dry, steady breeze
bed(DES, [(0, 5.95, 0.8), (8.8, 18.25, 1.0), (21.0, 22.35, 0.6), (23.15, 26.85, 0.8), (26.85, 29.45, 0.7), (38.75, 51.75, 0.9), (51.75, DUR, 1.0)], 0.012)
ROOM = np.stack([roomtone(DUR, 21), roomtone(DUR, 22)]); bed(ROOM, [(5.95, 8.8, 1.0), (18.25, 21.0, 1.0), (22.35, 23.15, 1.0), (29.45, 33.3, 0.9)], 0.008)
NIGHT = np.stack([crickets(DUR, 1.0, 51, 4600), crickets(DUR, 1.0, 52, 4300)]); bed(NIGHT, [(26.85, 29.45, 0.5), (36.35, 38.75, 0.9), (51.75, DUR, 0.4)], 0.003)
PINE = np.stack([wind(DUR, 41, 0.3, 200, 2500), wind(DUR, 42, 0.3, 200, 2500)]); bed(PINE, [(36.35, 38.75, 1.0)], 0.008)
CITY = np.stack([murmur(DUR, 1.0, 61, 8), murmur(DUR, 1.0, 62, 8)]); bed(CITY, [(33.3, 36.35, 1.0)], 0.004)
clock = np.zeros(N)   # the office's wall clock (faint)
for a, b in [(5.95, 8.8), (18.25, 21.0), (22.35, 23.15), (29.45, 33.3)]:
    for at in np.arange(np.ceil(a), b, 1.0): c = tick(0.5); i = int(at * SR); clock[i:i + len(c)] += c[:max(0, min(len(c), N - i))]
amb += pan_st(clock, -0.5) * 0.0015
bl = np.zeros(N)   # a few desert birds at dawn and by day
for at in [0.6, 2.4, 4.6, 10.4, 15.2, 40.1, 44.9]: b = lark(0.6, 1.0, int(at * 10)); i = int(at * SR); bl[i:i + len(b)] += b[:max(0, min(len(b), N - i))]
amb += pan_st(bl, 0.35) * 0.0022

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
fx.y *= 2.5; amb *= 3.0
mix = np.stack([voice, voice]) * 0.95 + music * music_g * (1 - 0.38 * duckv) + fx.y * (1 - 0.42 * duckv) + amb * (1 - 0.25 * duckv)
fo = int(1.0 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')

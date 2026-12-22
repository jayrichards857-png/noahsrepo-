# ================= THE FIRST DRUNK-DRIVING ARREST (London, 1897): score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is an original waltz in the manner of the late-Victorian music hall ("The Hummingbird Waltz"). It opens in
# D minor as a tipsy night waltz: a clarinet that slides and wobbles over an oom-pah-pah bass. Daylight turns it to F major on a
# street barrel organ. The swerve breaks it into tremolo strings and a racing pulse; the impact stops the band dead. The
# constable gets a plodding bassoon; the court a mock-solemn harmonium with one orchestral stab per "fined 20 shillings".
# "The first person recorded..." brings the tune back broad and serious on horns and strings, "just weeks" returns the barrel organ at full
# strength, and it settles on a quiet F for the end card.
# Sound effects follow the scene's own numbers: road speed (4.3 m/s for Smith's cab, 3.3 m/s for the traffic), the trot
# phase of each horse, the kerb climb, the impact at 16.06, the glass ballistics, the constable's stride, the overlay's events.
HIT = 16.06
HIP = 0.74
def hsh(i, k=0):
    h = np.sin(i * 127.1 + k * 311.7 + 0.5) * 43758.5453; return h - np.floor(h)
def ease(k): k = np.clip(k, 0, 1); return k * k * (3 - 2 * k)
STR = lambda k: 2 * HIP * np.sin(0.48 * k)
def walk_steps(t0, speed, stride, a, b, off=0.0):   # footfalls of a walker who started (phase 0) at t0
    out = []; n = 1
    while True:
        at = t0 + n * stride / speed + off; n += 1
        if at > b: break
        if at >= a: out.append(at)
    return out

# ---------------- SFX for this short ----------------
def tick(vel=1.0):
    n = int(0.03 * SR); t = tt(n); x = np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 260) + 0.4 * filt(nz(n), 3000, 9000) * np.exp(-t * 400)
    return vel * norm(x)
def coin(vel=1.0, seed=6):   # a silver shilling put down on a pile
    r = np.random.default_rng(seed); n = int(0.4 * SR); t = tt(n); f = r.uniform(3600, 4900)
    x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for m, a, d in [(1, 1, 18), (1.48, 0.6, 26), (2.3, 0.3, 38)])
    return vel * norm(x + 0.5 * filt(r.standard_normal(n), 3000, 10000) * np.exp(-t * 250))
def swish(vel=1.0, dur=0.22, seed=3):
    r = np.random.default_rng(seed); n = int(dur * SR); k = tt(n) / dur
    return vel * norm(filt(r.standard_normal(n), 600, 5000) * np.sin(np.pi * k) ** 2)
def motor(dur, sp_pts, vel=1.0, seed=1):   # the Bersey's electric motor and chain: a hum that climbs with speed, gear whine, a little chain chatter
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); sp = env_pts(sp_pts, n)
    f = 38 + 34 * sp; f = f * (1 + 0.006 * np.sin(2 * np.pi * 1.3 * t) + 0.004 * np.sin(2 * np.pi * 5.1 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.55 * np.sin(2 * ph + 1) + 0.4 * np.sin(3 * ph) + 0.22 * np.sin(5 * ph + 2)
    x += 0.16 * np.sin(9 * ph) + 0.10 * np.sin(14.03 * ph) * (0.7 + 0.3 * np.sin(ph / 2))
    ch = filt(r.standard_normal(n), 1800, 5200) * np.maximum(0, np.sin(ph / 4)) ** 8
    return vel * norm(filt(x + 0.25 * ch, 45, 5500, 2)) * np.clip(sp * 4, 0, 1) ** 0.7
def setts(dur, sp_pts, vel=1.0, seed=2, iron=False):   # wheels on granite setts: a low rumble broken up by the joints; iron tyres grind and ring more
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); sp = env_pts(sp_pts, n); ph = np.cumsum(sp / 0.16) / SR
    joint = 0.45 + 0.55 * np.abs(np.sin(np.pi * ph + 0.6 * np.sin(2 * np.pi * 0.9 * t)))
    x = filt(r.standard_normal(n), 60, 420) * joint + (0.42 if iron else 0.14) * filt(r.standard_normal(n), 700, 3600) * joint ** 3
    return vel * norm(x) * (sp / max(1e-6, sp.max())) ** 0.8
def hoof(vel=1.0, seed=0, f=1.0):   # an iron shoe on stone: a hollow clop and a short ring
    r = np.random.default_rng(seed); n = int(0.16 * SR); t = tt(n); f0 = r.uniform(620, 760) * f
    x = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 60) + 0.6 * np.sin(2 * np.pi * f0 * 1.83 * t) * np.exp(-t * 80) + 0.16 * np.sin(2 * np.pi * f0 * 5.2 * t) * np.exp(-t * 60)
    return vel * norm(x + 0.45 * filt(r.standard_normal(n), 300, 5000) * np.exp(-t * 130))
def jingle(vel=1.0, seed=0):   # harness brass
    r = np.random.default_rng(seed); n = int(0.25 * SR); t = tt(n)
    return vel * norm(sum(np.sin(2 * np.pi * r.uniform(4200, 7800) * t + r.uniform(0, 6)) * np.exp(-t * r.uniform(14, 30)) for _ in range(5)))
def pts(z0, v, zc, a, b, near=5.0, side=2.0):   # loudness of something that passes the camera: (t, gain) pairs
    ts = np.linspace(a, b, 24); return [(x - a, min(1.0, near / np.hypot(near * 0.8, np.hypot(z0 + v * (x - a) - zc, side)))) for x in ts]
def horse(a, b, gain, pan, d0=0.0, seed=0, f=1.0, tr=3.3, near=None, iron=True):   # a trotting horse and its iron-shod vehicle, a..b, with its own stride phase and a level curve
    g = near or [(0, 1), (b - a, 1)]; gt, gv = zip(*g); n = 0
    for leg in range(4):
        off = [0, np.pi, np.pi / 2, 1.5 * np.pi][leg]; k0 = int(np.floor((d0 * 2.1 + off) / (2 * np.pi))) - 1
        for k in range(k0, k0 + 80):
            at = a + ((k * 2 * np.pi - np.pi / 2 - off) / 2.1 - d0) / tr   # the leg is furthest forward: the shoe lands
            if a <= at < b - 0.03: fx.add(hoof(0.75 + 0.25 * hsh(n, seed), seed * 100 + n % 9, f * (1.0 if leg % 2 else 0.88)), at, gain * np.interp(at - a, gt, gv), pan); n += 1
    if iron: x = setts(b - a, [(0, tr), (b - a, tr)], 1.0, seed + 50, True); fx.add(x * env_pts(g, len(x)) * seg(len(x), 0.05, 0.05), a, gain * 0.62, pan)
    for j, at in enumerate(np.arange(a + 0.2, b - 0.2, 0.907)): fx.add(jingle(0.7, seed + j), at, gain * 0.12, pan)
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
def whistle(dur=0.9, vel=1.0):   # a constable's two-tone whistle: two close discordant pipes and breath
    n = int(dur * SR); t = tt(n); fl = 1 + 0.004 * np.sin(2 * np.pi * 7 * t); x = 0
    for f in (2050, 2215): x = x + np.sin(2 * np.pi * np.cumsum(f * fl) / SR) + 0.2 * np.sin(4 * np.pi * np.cumsum(f * fl) / SR)
    e = np.minimum(1, t / 0.03) * np.clip((dur - t) / 0.12, 0, 1) * (0.85 + 0.15 * np.sin(2 * np.pi * 11 * t)); return vel * norm(x + 0.35 * filt(nz(n), 1500, 6000)) * e
def boot(vel=1.0, seed=8):   # a nailed boot on York stone
    r = np.random.default_rng(seed); n = int(0.14 * SR); t = tt(n)
    x = np.sin(2 * np.pi * 95 * t) * np.exp(-t * 48) + 0.7 * filt(r.standard_normal(n), 250, 3200) * np.exp(-t * 75); i = int(0.035 * SR); x[i:] += 0.35 * filt(r.standard_normal(n - i), 1800, 7000) * np.exp(-t[:n - i] * 120)
    return vel * norm(x)
def scritch(vel=1.0, seed=9):   # broken glass under a boot
    r = np.random.default_rng(seed); n = int(0.16 * SR); x = np.zeros(n)
    for _ in range(9): m = int(0.02 * SR); i = r.integers(0, n - m); x[i:i + m] += r.uniform(0.3, 1) * np.sin(2 * np.pi * r.uniform(3000, 8000) * tt(m)) * np.exp(-tt(m) * 220)
    return vel * norm(x + 0.3 * filt(r.standard_normal(n), 3000, 10000) * np.exp(-tt(n) * 30))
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

fx = Bus()
# ---- 1-2. hook and sway (0 - 6.15): Smith's cab at a steady 4.3 m/s, coming closer, then alongside; it sways ----
near = [(0, 0.35), (3.4, 0.85), (3.5, 1.0), (6.15, 1.0)]
x = motor(6.2, [(0, 1.0), (6.2, 1.0)], 1.0, 1); fx.add(x * env_pts(near, len(x)) * seg(len(x), 0.25, 0.3), 0, 0.017, 0.05)
x = setts(6.2, [(0, 4.3), (6.2, 4.3)], 1.0, 2); fx.add(x * env_pts(near, len(x)) * seg(len(x), 0.25, 0.3), 0, 0.02, 0.05)
for j, at in enumerate([3.75, 4.55, 5.35]): fx.add(creak(0.4, 0.8, 260 + 30 * j, 30 + j), at, 0.006, 0.1)   # the box seat creaks under him
fx.add(bigben(196, 4.0), 0.25, 0.014, -0.4)
# ---- 3. george (6.15 - 8.35): daylight; the hat comes up at 6.75 - 7.05; a hansom trots by ----
horse(6.15, 8.42, 0.013, -0.45, 6.15 * 3.3, 1, near=[(0, 0.6), (1.0, 1.0), (2.27, 0.75)])
fx.add(swish(0.6, 0.28, 40), 6.76, 0.012, 0.05); fx.add(swish(0.4, 0.28, 41), 7.6, 0.007, 0.05)
# ---- 4. city (8.35 - 12.4): omnibus (a pair), dray, growler, two hansoms, and Smith's hum rolling towards us ----
horse(8.35, 12.5, 0.012, -0.35, 0, 2, near=[(0, 0.7), (2.0, 1.0), (4.15, 0.7)]); horse(8.35, 12.5, 0.007, -0.35, 0.3, 3, 0.94, iron=False)
horse(8.35, 12.5, 0.006, -0.3, 1.7, 4, 0.85); horse(8.35, 12.5, 0.007, 0.3, 2.0, 5, 1.04, near=[(0, 0.4), (4.15, 1.0)]); horse(8.35, 12.5, 0.005, 0.35, 0.6, 6, 1.1, near=[(0, 0.4), (4.15, 0.9)])
x = motor(4.15, [(0, 0.77), (4.15, 0.77)], 1.0, 3); fx.add(x * env_pts([(0, 0.3), (4.15, 1.0)], len(x)) * seg(len(x), 0.3, 0.2), 8.35, 0.016, 0.25)
# ---- 5-6. night, crash (12.4 - 18.85): the same steady cab; the motor races as it swerves; two bumps up the kerb; the impact ----
x = motor(HIT + 0.75 - 12.4, [(0, 1.0), (1.3, 1.0), (2.6, 1.12), (HIT - 12.4, 1.2), (HIT - 12.4 + 0.75, 0.05)], 1.0, 4); fx.add(x * env_pts([(0, 0.35), (2.5, 0.6), (2.56, 1.0), (4.41, 1.0)], len(x)) * seg(len(x), 0.2, 0.1), 12.4, 0.02, 0.0)
x = setts(HIT - 12.4, [(0, 4.3), (HIT - 12.4, 4.3)], 1.0, 5); fx.add(x * env_pts([(0, 0.35), (2.5, 0.6), (2.56, 1.0), (3.66, 1.1)], len(x)) * seg(len(x), 0.2, 0.01), 12.4, 0.026, 0.0)
n = int(0.75 * SR); t_ = tt(n); sk = filt(nz(n), 700, 2600) * np.sin(np.pi * t_ / 0.75) ** 1.5 * (0.6 + 0.4 * np.sin(2 * np.pi * 47 * t_)); fx.add(norm(sk), 14.5, 0.011, 0.1)   # solid tyres scrubbing sideways over the setts
for at, g in [(15.28, 0.8), (15.33, 0.6), (15.74, 1.0), (15.79, 0.75)]: fx.add(thud(1.0, int(at * 100), 85), at, 0.04 * g, 0.0)
fx.add(jingle(1.0, 60), 15.3, 0.006); fx.add(jingle(1.0, 61), 15.76, 0.007)
fx.add(crunch_wood(1.0), HIT, 0.105, 0.0); fx.add(boom(2.4, 0.9, 60, 28), HIT, 0.07); fx.add(glass(1.7, 1.0, 80, 62), HIT + 0.01, 0.07, -0.1); fx.add(glass(1.5, 0.7, 50, 63), HIT + 0.09, 0.03, 0.25)
for j in range(9): fx.add(thud(0.7, 70 + j, 110 + 50 * hsh(j, 1)), HIT + 0.5 + 0.15 * hsh(j, 2), 0.013, -0.3 + 0.6 * hsh(j, 3))   # the display lands (0.5 - 0.65 s after impact)
for j in range(12): m = bell(2600 + 4200 * hsh(j, 4), 0.25, 1.0) * np.exp(-tt(int(0.25 * SR)) * 18); fx.add(m, HIT + 1.1 + 1.5 * hsh(j, 5) ** 1.3, 0.0042 * (0.4 + 0.6 * hsh(j, 6)), -0.4 + 0.8 * hsh(j, 7))   # the last bits drop from the frame
fx.add(hiss(1.6, 0.6) * np.exp(-tt(int(1.6 * SR)) * 1.6), HIT + 0.1, 0.006); fx.add(creak(0.5, 0.8, 210, 64), 17.0, 0.007, 0.15)
fx.add(whistle(0.55, 0.9), 18.22, 0.0085, 0.5)
# ---- 7. police (18.85 - 22.7): the constable's boots (1.75 m/s until 20.0), glass underfoot, the palm (19.45), the lantern (20.2) ----
for j, at in enumerate(walk_steps(18.0, 1.75, STR(0.85), 18.55, 20.02)): fx.add(boot(0.9, 80 + j), at, 0.02 + 0.004 * j, -0.3); fx.add(scritch(0.7, 90 + j), at + 0.01, 0.0045, -0.3)
fx.add(boot(0.7, 88), 20.04, 0.018, -0.3); fx.add(swish(0.7, 0.24, 42), 19.44, 0.012, -0.2)
fx.add(swish(0.4, 0.3, 43), 20.2, 0.006, -0.2); fx.add(click(1.0, 0.02, 1400, 7000), 20.52, 0.011, -0.15); fx.add(click(0.7, 0.03, 900, 5000), 20.57, 0.009, -0.15)   # the lantern's shutter
fx.add(swish(0.5, 0.25, 44), 20.66, 0.008, 0.2)
for j, at in enumerate([20.95, 21.75, 22.35]): fx.add(scritch(0.5, 100 + j), at, 0.0035, 0.2)   # he shuffles
# ---- 8-9. court (22.7 - 27.7): the room, the nib, the bench creaking, the public stirring at the fine; a shilling per tick (events) ----
fx.add(murmur(5.0, 1.0, 110, 7) * env_pts([(0, 0.9), (1.4, 0.55), (3.2, 0.4), (3.5, 1.0), (5.0, 0.7)], int(5.0 * SR)), 22.7, 0.0075, 0.0)
fx.add(pen(4.7, 1.0, 111), 22.9, 0.007, -0.35); fx.add(creak(0.35, 0.7, 280, 112), 22.95, 0.006, 0.2); fx.add(creak(0.3, 0.7, 320, 113), 24.4, 0.006, 0.0)
fx.add(swish(0.5, 0.25, 114), 25.72, 0.009, 0.05)
# ---- 10. nar (27.7 - 30.35): the living street behind the narrator ----
horse(27.65, 30.42, 0.009, -0.5, 0, 7, near=[(0, 1.0), (2.7, 0.6)]); horse(27.65, 30.42, 0.007, -0.1, 0, 8, 1.06, near=[(0, 0.4), (2.7, 0.8)]); horse(27.65, 30.42, 0.006, -0.55, 1, 9, 0.93, near=[(0, 1.0), (2.7, 0.7)])
x = motor(2.75, [(0, 0.77), (2.75, 0.77)], 1.0, 5); fx.add(x * env_pts([(0, 0.35), (2.75, 1.0)], len(x)) * seg(len(x), 0.2, 0.2), 27.65, 0.008, -0.3)
# ---- 11. first (30.35 - 36.25): the pair walk up the pavement at 0.82 m/s; the cutting comes up over them (events) ----
for wi, (pn, off) in enumerate([(-0.3, 0.0), (0.3, 0.05)]):
    for j, at in enumerate(walk_steps(30.35, 0.82, STR(0.5), 30.4, 36.2, off)): fx.add(boot(0.7, 120 + j + 20 * wi), at, (0.012 if at < 31.4 else 0.006) * (1.1 if wi else 0.8), pn)
fx.add(bigben(174.6, 4.0), 31.56, 0.011, 0.35)
# ---- 12. weeks (36.25 - 41.0): three Hummingbirds in a row, one hum each, a tone apart; horses the other way; the boy's paper ----
for j, (g0, g1) in enumerate([(0.9, 1.0), (0.6, 0.9), (0.35, 0.8)]):
    s_ = 0.77 * [1, 1.09, 0.93][j]; x = motor(4.8, [(0, s_), (4.8, s_)], 1.0, 6 + j); fx.add(x * env_pts([(0, g0), (4.8, g1)], len(x)) * seg(len(x), 0.25, 0.25), 36.2, 0.0105, 0.1 + 0.15 * j)
x = setts(4.8, [(0, 3.3), (4.8, 3.3)], 1.0, 9); fx.add(x * seg(len(x), 0.25, 0.25), 36.2, 0.013, 0.2)
horse(36.2, 41.1, 0.010, -0.5, 0, 10, near=[(0, 1.0), (4.8, 0.5)]); horse(36.2, 41.1, 0.009, -0.5, 1, 11, 0.93, near=[(0, 0.5), (3.0, 1.0), (4.8, 0.8)])
fx.add(paper(0.7, 0.3), 37.02, 0.007, 0.35)
for j in range(8): fx.add(paper(0.35, 0.16), 37.5 + j * np.pi / 7, 0.0028, 0.35)
# ---- 13. end (41.0 - 42.8) ----
horse(41.0, 42.7, 0.006, -0.3, 0, 12, near=[(0, 1.0), (1.7, 0.3)]); x = motor(1.75, [(0, 0.77), (1.75, 0.77)], 1.0, 12); fx.add(x * env_pts([(0, 1.0), (1.75, 0.2)], len(x)) * seg(len(x), 0.1, 0.4), 41.0, 0.008, 0.1)
# ---- overlay events ----
EV = json.load(open('events.json')); nc = 0
for e in EV:
    k, at = e['kind'], e['t']
    if at > DUR: continue
    if k == 'title': fx.add(boom(2.2, 0.6, 46, 28), at, 0.034)
    elif k == 'hdr': fx.add(whoosh(0.35, 0.8), at - 0.18, 0.006)
    elif k == 'tick' and at < 30: fx.add(coin(0.55 if e.get('soft') else 0.9, 130 + nc), at, 0.0085 if e.get('soft') else 0.013, pan=-0.3); nc += 1
    elif k == 'tick': fx.add(tick(0.4 if e.get('soft') else 0.7), at, 0.004 if e.get('soft') else 0.008, pan=-0.4)
    elif k == 'chip': fx.add(paper(0.6, 0.25), at, 0.005)
    elif k == 'inset': fx.add(whoosh(0.4, 0.7), at - 0.1, 0.005)
    elif k == 'route': fx.add(pen(0.7, 0.8, 140), at, 0.006, -0.3)
    elif k == 'news': fx.add(whoosh(0.4, 0.8), at - 0.1, 0.007); fx.add(paper(1.0, 0.5), at, 0.016); fx.add(paper(0.6, 0.2), at + 0.42, 0.008)
    elif k == 'mark': fx.add(pen(0.45, 1.0, 141), at, 0.013, 0.1)
    elif k == 'end': fx.add(paper(0.7, 0.4), at - 0.1, 0.007)
fx.y *= env_pts([(0, 1.0), (6.1, 1.0), (6.3, 2.3), (8.4, 2.0), (8.7, 1.55), (12.2, 1.2), (12.5, 1.15), (15.9, 1.1), (16.0, 1.0), (17.3, 1.15), (18.4, 1.4), (18.7, 2.4), (22.5, 2.6), (22.8, 1.9), (27.5, 1.9), (27.8, 1.9), (30.2, 1.6), (30.4, 1.9), (36.1, 1.9), (36.4, 1.15), (41, 1.2), (42.8, 1.3)])
fx.y = reverb(fx.y, 1.1, 0.12, seed=7)

# ================= MUSIC =================
music = np.zeros((2, N))
def put(x, at, gain=1.0, pan=0.0, bus=None):
    bus = music if bus is None else bus
    i = int(round(at * SR)); st = pan_st(x, pan) if x.ndim == 1 else x
    if i < 0: st = st[:, -i:]; i = 0
    L = min(st.shape[1], N - i)
    if L > 0: bus[:, i:i + L] += gain * st[:, :L]
def slide(f, dur, bend):   # frequency track: scoop up into the note by `bend` semitones
    t = tt(int(dur * SR)); return f * 2 ** (-bend * np.exp(-t / 0.05) / 12)
def clarinet(f, dur, vel=0.2, bend=0.0, wob=0.0):   # odd harmonics, a breathy edge; `wob` makes it tipsy
    n = int((dur + 0.08) * SR); t = tt(n); ff = np.interp(np.arange(n), np.arange(int(dur * SR)), slide(f, dur, bend)) * (1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.25) + wob * np.sin(2 * np.pi * 1.7 * t + 0.8))
    ph = 2 * np.pi * np.cumsum(ff) / SR; x = np.sin(ph) + 0.08 * np.sin(2 * ph) + 0.42 * np.sin(3 * ph) + 0.05 * np.sin(4 * ph) + 0.18 * np.sin(5 * ph) + 0.07 * np.sin(7 * ph) + 0.03 * filt(nz(n), 1500, 6000)
    return vel * norm(filt(x, 90, 4200, 2)) * np.minimum(1, t / 0.022) * np.clip((dur + 0.08 - t) / 0.08, 0, 1)
def bassoon(f, dur, vel=0.25):
    n = int((dur + 0.06) * SR); t = tt(n); ph = 2 * np.pi * f * np.cumsum(1 + 0.004 * np.sin(2 * np.pi * 5 * t)) / SR
    x = 0.7 * np.sin(ph) + np.sin(2 * ph) + 0.9 * np.sin(3 * ph) + 0.55 * np.sin(4 * ph) + 0.35 * np.sin(5 * ph) + 0.2 * np.sin(6 * ph) + 0.12 * np.sin(8 * ph)
    return vel * norm(filt(x, 60, 1900, 2)) * np.minimum(1, t / 0.018) * np.clip((dur + 0.06 - t) / 0.06, 0, 1)
def organ(f, dur, vel=0.2):   # one note on a street barrel organ: stopped flute pipes with a chiff, slightly out of true
    n = int((dur + 0.07) * SR); t = tt(n); x = 0
    for m, a, d in [(1, 1, 0.0012), (2, 0.55, -0.0016), (3, 0.16, 0.001), (4, 0.2, 0.002)]: x = x + a * np.sin(2 * np.pi * f * m * (1 + d) * t + m)
    x = x * (1 + 0.05 * np.sin(2 * np.pi * 6.1 * t)); x += 0.35 * filt(nz(n), f * 1.5, min(9000, f * 6)) * np.exp(-t * 60) + 0.02 * filt(nz(n), 1000, 6000)
    return vel * norm(x) * np.minimum(1, t / 0.012) * np.clip((dur + 0.07 - t) / 0.07, 0, 1)
def harmonium(notes, dur, vel=0.2):
    n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for nm in notes:
        for det in (-0.0018, 0.0021):
            ph = hz(nm) * (1 + det) * t; x += (2 * (ph % 1) - 1) * 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * ph))
    return vel * norm(filt(x, 90, 1500, 2)) * np.minimum(1, t / 0.12) * np.clip((dur - t) / 0.2, 0, 1) * (1 + 0.04 * np.sin(2 * np.pi * 4.7 * t))
def tremolo(notes, dur, vel=0.2, rate=11, bright=1700, att=0.3, rel=0.3): x = strings(notes, dur, vel, att, rel, bright); return x * (0.62 + 0.38 * np.sin(2 * np.pi * rate * tt(len(x))))
def bdrum(vel=1.0):
    n = int(0.6 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(52 * (1 + 1.2 * np.exp(-t * 30))) / SR) * np.exp(-t * 7) + 0.2 * filt(nz(n), 50, 400) * np.exp(-t * 30))
def tuba(nm, dur, vel=0.3): return brass([nm], dur, vel, 0.02, 0.12, 700, 0.0)
def stab(notes, vel=0.2, dur=0.2, bright=2400): return brass(notes, dur, vel, 0.01, 0.1, bright, 0.0)
# chords: (bass on 1, notes for the pah-pah)
CH = {'Dm': ('D2', ['A3', 'D4', 'F4']), 'Gm': ('G2', ['Bb3', 'D4', 'G4']), 'Dm/A': ('A1', ['A3', 'D4', 'F4']), 'A7': ('A1', ['A3', 'C#4', 'G4']), 'C7': ('C2', ['Bb3', 'C4', 'E4']),
      'F': ('F2', ['A3', 'C4', 'F4']), 'F/A': ('A1', ['A3', 'C4', 'F4']), 'Bb': ('Bb1', ['Bb3', 'D4', 'F4']), 'C': ('C2', ['G3', 'C4', 'E4']), 'Dm7': ('D2', ['A3', 'C4', 'F4']), 'Gm7': ('G2', ['Bb3', 'D4', 'F4'])}
# the tune (original), one bar per row as (beat, note, beats)
MINOR = [[(0, 'D5', 1.5), (1.5, 'E5', .5), (2, 'F5', 1)], [(0, 'G5', 1), (1, 'F5', .5), (1.5, 'D5', .5), (2, 'Bb4', 1)], [(0, 'A4', 1.5), (1.5, 'D5', .5), (2, 'F5', 1)], [(0, 'E5', 1), (1, 'C#5', 1), (2, 'G4', 1)], [(0, 'C5', 1), (1, 'D5', .5), (1.5, 'E5', .5), (2, 'G5', 1)]]
MAJOR = [[(0, 'A4', 1), (1, 'C5', 1), (2, 'F5', 1)], [(0, 'E5', 1.5), (1.5, 'D5', .5), (2, 'A4', 1)], [(0, 'Bb4', 1), (1, 'D5', 1), (2, 'G5', 1)], [(0, 'F5', 1.5), (1.5, 'E5', .5), (2, 'C5', 1)], [(0, 'E5', 1), (1, 'G5', 1), (2, 'C#5', 1)]]
def play(bars, t0, bar, fn, vel, semis=0, pan=0.0, legato=0.92, bus=None):
    b = bar / 3
    for i, row in enumerate(bars):
        for at, nm, d in row: put(fn(hz(nm) * 2 ** (semis / 12), d * b * legato, vel), t0 + i * bar + at * b, 1.0, pan, bus)
def waltz(prog, t0, bar, vel=1.0, bass='tuba', pah='pizz', drum=False):
    b = bar / 3
    for i, c in enumerate(prog):
        lo, ns = CH[c]; at = t0 + i * bar
        put(tuba(lo, b * 0.8, 0.3 * vel) if bass == 'tuba' else pizz(hz(lo), 0.5 * vel, 0.7), at, 1.0, -0.1)
        if drum: put(bdrum(0.42 * vel), at)
        for k in (1, 2):
            for j, nm in enumerate(ns):
                put(pizz(hz(nm), 0.2 * vel, 0.35) if pah == 'pizz' else organ(hz(nm), b * 0.42, 0.075 * vel), at + k * b + 0.008 * j, 1.0, 0.2)
            if drum: put(brushes(0.09 * vel, 0.14), at + k * b, 1.0, 0.25)
# A. hook and sway 0 - 6.15: the tipsy night waltz in D minor, five bars; the clarinet scoops, wobbles and drags behind the beat
BA = 6.15 / 5
put(pad(['D2', 'A2', 'F3'], 6.3, 0.13, 0.6, 0.6), 0.0); waltz(['Dm', 'Gm', 'Dm/A', 'A7', 'C7'], 0.0, BA, 0.9)
play(MINOR, 0.05, BA, lambda f, d, v: clarinet(f, d, v, 1.4, 0.011), 0.23, pan=0.15, legato=1.0)
for j, at in enumerate([0.0, 2 * BA]): put(timp(hz('D2'), 0.4, 1.4), at)
put(swell_cym(0.9, 0.2), 5.25)
# B. george and city 6.15 - 12.4: F major, the barrel organ; the band joins for the city; the last bar darkens (A7)
BB = 6.25 / 5
put(cymbal(0.22, 1.4), 6.15, 1.0, 0.25); waltz(['F', 'Dm7'], 6.15, BB, 0.85, pah='organ'); waltz(['Gm', 'C7', 'A7'], 6.15 + 2 * BB, BB, 1.0, pah='organ', drum=True)
play(MAJOR, 6.15, BB, organ, 0.17, 0, 0.12); play(MAJOR[2:], 6.15 + 2 * BB, BB, lambda f, d, v: glock(f, 0.9, v), 0.07, 12, 0.35); play(MAJOR[2:], 6.15 + 2 * BB, BB, lambda f, d, v: horn(f, d + 0.1, v), 0.1, -12, -0.2)
for at, ns, d in [(8.35, ['Bb3', 'D4', 'G4'], 1.55), (9.9, ['Bb3', 'C4', 'E4'], 1.25), (11.15, ['A3', 'C#4', 'G4'], 1.3)]: put(strings(ns, d + 0.4, 0.12, 0.35, 0.4, 2200), at)
put(cymbal(0.24, 1.6), 8.65, 1.0, 0.25)
# C. night and swerve 12.4 - 16.06: the waltz loses its footing: tremolo strings, a pulse that speeds up, a clarinet slide on "swerved", a riser
put(tremolo(['D3', 'A3', 'D4'], 3.7, 0.15, 11, 1500, 0.3, 0.05) * env_pts([(0, 0.5), (1.3, 0.6), (3.6, 1.5), (3.7, 1.5)], int(3.7 * SR)), 12.4); put(strings(['D2'], 3.7, 0.16, 0.3, 0.05, 500), 12.4)
at, gap = 12.4, 0.5
while at < HIT - 0.1: put(timp(hz('D2'), 0.22 + 0.45 * (at - 12.4) / 3.66, 0.7), at); put(pizz(hz('D3' if gap > 0.3 else 'Eb3'), 0.25, 0.3), at + gap / 2, 1.0, 0.2); at += gap; gap = max(0.16, gap * 0.9)
play([MINOR[0]], 12.45, 1.3, lambda f, d, v: clarinet(f, d, v, 2.0, 0.018), 0.17, pan=0.15)
n = int(1.35 * SR); t_ = tt(n); gl = hz('A4') * 2 ** (np.where(t_ < 0.55, 7 * (t_ / 0.55) ** 1.3, 7 + 5 * ((t_ - 0.55) / 0.8) ** 2) / 12) * (1 + 0.02 * np.sin(2 * np.pi * 3.1 * t_)); ph = 2 * np.pi * np.cumsum(gl) / SR
put(0.17 * norm(filt(np.sin(ph) + 0.4 * np.sin(3 * ph) + 0.17 * np.sin(5 * ph), 90, 4500, 2)) * np.minimum(1, t_ / 0.05) * np.clip((1.35 - t_) / 0.05, 0, 1), 14.42, 1.0, 0.1)
put(tremolo(['Eb4', 'A4', 'D5'], 1.6, 0.13, 13, 2600, 1.2, 0.03), 14.45); put(riser(1.5, 0.22, 300, 5000), HIT - 1.5); put(swell_cym(1.3, 0.3), HIT - 1.3)
# D. impact 16.06 - 18.85: one ugly chord, then nothing but a low string and a music-box fragment that runs down
put(stab(['D2', 'A2', 'Eb3', 'A3', 'D4', 'G#4'], 0.34, 0.7, 2600), HIT); put(timp(hz('D2'), 1.0, 2.0), HIT); put(cymbal(0.5, 2.6), HIT, 1.0, -0.15)
put(strings(['D2', 'A2'], 3.0, 0.1, 0.8, 0.7, 500), 16.5)
for j, (nm, at) in enumerate([('D6', 17.1), ('F6', 17.42), ('A5', 17.8), ('E6', 18.3)]): put(celesta(hz(nm), 1.4, 0.10 - 0.012 * j), at, 1.0, 0.3)
# E. police 18.85 - 22.7: three bars of a plodding bassoon with pizzicato: the long arm of the law; a queasy clarinet answer on "intoxicated"
BE = 3.85 / 3; b = BE / 3
for i, row in enumerate([['D2', 'A2', 'D3', 'C#3', 'A2', 'E2'], ['F2', 'A2', 'D3', 'F3', 'E3', 'D3'], ['A2', 'C#3', 'E3', 'G2', 'A2', 'C#3']]):
    for j, nm in enumerate(row): put(bassoon(hz(nm), b * 0.3, 0.23 if j % 2 == 0 else 0.17), 18.85 + i * BE + j * b / 2, 1.0, -0.15)
    for k in (1, 2):
        for nm in CH[['Dm', 'Dm/A', 'A7'][i]][1]: put(pizz(hz(nm), 0.15, 0.3), 18.85 + i * BE + k * b, 1.0, 0.25)
put(timp(hz('D2'), 0.5, 1.2), 18.85); put(stab(['D3', 'A3', 'D4'], 0.16, 0.25, 1500), 19.68)
play([[(0, 'A4', .5), (.5, 'Bb4', .5), (1, 'G#4', .5), (1.5, 'A4', 1.3)]], 21.34, BE, lambda f, d, v: clarinet(f, d, v, 2.2, 0.022), 0.18, pan=0.2)
# F. court 22.7 - 27.7: a mock-solemn harmonium; the band slams "fined" home; a cheeky pizzicato tail
for at, ns, d in [(22.7, ['D3', 'F3', 'A3', 'D4'], 1.3), (23.95, ['Bb2', 'F3', 'Bb3', 'D4'], 0.65), (24.55, ['G2', 'D3', 'Bb3', 'D4'], 0.65), (25.15, ['A2', 'E3', 'A3', 'C#4'], 0.85)]: put(harmonium(ns, d, 0.16), at, 1.0, 0.0)
put(clarinet(hz('F4'), 0.5, 0.1, 0.5), 23.0, 1.0, 0.2); put(clarinet(hz('E4'), 0.5, 0.1, 0.5), 23.5, 1.0, 0.2); put(clarinet(hz('D4'), 0.9, 0.1, 0.5), 23.98, 1.0, 0.2)
put(stab(['D2', 'A2', 'D3', 'F3', 'A3', 'D4'], 0.28, 0.5, 2200), 25.98); put(timp(hz('D2'), 0.85, 1.6), 25.98); put(bdrum(0.6), 25.98); put(strings(['D3', 'F3', 'A3'], 1.2, 0.12, 0.05, 0.6, 1600), 25.98)
for j, nm in enumerate(['D4', 'F4', 'A4', 'G4', 'E4', 'C#4']): put(pizz(hz(nm), 0.24, 0.4), 26.78 + j * 0.15, 1.0, 0.2)
# G. nar 27.7 - 30.35: light and expectant: harp and celesta over a held dominant, a drum and cymbal swell into the big statement
for i, (c, at) in enumerate([('F', 27.7), ('C7', 29.02)]):
    lo, ns = CH[c]; put(pizz(hz(lo), 0.42, 0.7), at, 1.0, -0.1)
    for j, nm in enumerate(ns + [ns[1], ns[2], ns[1]]): put(harp(hz(nm) * (2 if j > 2 else 1), 1.2, 0.17), at + j * 1.3 / 6, 1.0, 0.25)
    put(strings(ns, 1.6, 0.1, 0.3, 0.4, 1700), at)
play([MAJOR[0]], 27.7, 1.32, lambda f, d, v: celesta(f, 1.4, v), 0.11, 12, 0.3)
put(troll(hz('A1'), 1.1, 0.05, 0.35, 16), 29.25); put(swell_cym(1.1, 0.3), 29.25)
# H. first 30.35 - 36.25: the tune broad and serious in D minor: horns over full strings, timpani; hits on "first", "arrested", "prosecuted"
BH = 5.9 / 5
for i, c in enumerate(['Dm', 'Gm', 'Dm/A', 'A7', 'C7']):
    lo, ns = CH[c]; at = 30.35 + i * BH; k = 0.8 + 0.1 * i
    put(strings([lo], BH + 0.4, 0.17 * k, 0.12, 0.35, 480), at); put(strings(ns + [ns[0][:-1] + '4' if ns[0][-1] == '3' else ns[0]], BH + 0.4, 0.17 * k, 0.15, 0.35, 1900), at); put(timp(hz(lo), 0.5 * k, 1.3), at)
    for q in (1, 2): put(pizz(hz(lo) * 2, 0.22 * k, 0.4), at + q * BH / 3, 1.0, -0.2)
play(MINOR, 30.35, BH, lambda f, d, v: horn(f, d + 0.15, v), 0.17, -12, -0.1, 1.0); play(MINOR[2:], 30.35 + 2 * BH, BH, lambda f, d, v: strings([f], d + 0.2, v, 0.06, 0.18, 3000), 0.09, 0, 0.2, 1.0)
for at, g in [(31.56, 1.0), (33.34, 0.8), (34.26, 0.8), (35.18, 1.0)]: put(bdrum(0.5 * g), at); put(cymbal(0.2 * g, 1.6), at, 1.0, 0.25)
put(swell_cym(1.0, 0.28), 35.25)
# I. weeks 36.25 - 41.0: the barrel organ and the whole band, F major, four bars into the cadence
BI = 4.75 / 4
WK = [MAJOR[0], MAJOR[1], MAJOR[2], [(0, 'F5', 1), (1, 'E5', 1), (2, 'G5', 1)]]
put(cymbal(0.4, 2.0), 36.25, 1.0, 0.25); waltz(['F', 'Dm7', 'Gm7', 'C7'], 36.25, BI, 1.05, pah='organ', drum=True)
play(WK, 36.25, BI, organ, 0.17, 0, 0.1); play(WK, 36.25, BI, lambda f, d, v: glock(f, 0.9, v), 0.08, 12, 0.35); play(WK, 36.25, BI, lambda f, d, v: clarinet(f, d, v, 0.6, 0.0), 0.11, 0, -0.25); play(WK, 36.25, BI, lambda f, d, v: horn(f, d + 0.1, v), 0.1, -12, -0.15)
for i, c in enumerate(['F', 'Dm7', 'Gm7', 'C7']): put(strings(CH[c][1], BI + 0.35, 0.13, 0.15, 0.3, 2300), 36.25 + i * BI)
for j, nm in enumerate(['C5', 'D5', 'E5', 'F5', 'G5', 'A5', 'Bb5', 'C6']): put(harp(hz(nm), 1.0, 0.13), 40.62 + j * 0.048, 1.0, 0.25)
put(troll(hz('C2'), 0.5, 0.1, 0.4, 16), 40.5)
# J. end 41.0 - 42.8: home: a warm F chord, a celesta echo of the first three notes, two soft plucks to shut the door
put(strings(['F2', 'C3', 'A3', 'C4', 'F4'], 1.8, 0.2, 0.05, 1.0, 1700), 41.0); put(horn(hz('F4'), 1.2, 0.12), 41.0); put(timp(hz('F1'), 0.6, 1.6), 41.0); put(cymbal(0.3, 1.8), 41.0, 1.0, 0.2); put(tuba('F1', 0.8, 0.25), 41.0)
for j, nm in enumerate(['A5', 'C6', 'F6']): put(celesta(hz(nm), 1.2, 0.11), 41.2 + j * 0.2, 1.0, 0.3)
put(pizz(hz('C3'), 0.4, 0.4), 41.95, 1.0, 0.0); put(pizz(hz('F2'), 0.5, 0.5), 42.15, 1.0, 0.0)
music = reverb(music, 1.9, 0.2, seed=5)
# automation: ride the score up where it is thin (daylight, the court, the quiet after the crash), so every scene has a bed under the voice
music *= env_pts([(0, 1.1), (6.0, 1.1), (6.2, 1.75), (12.3, 1.6), (12.6, 1.1), (15.9, 1.0), (16.6, 1.0), (17.2, 2.4), (18.7, 2.4), (18.9, 1.5), (22.5, 1.5), (22.8, 2.3), (25.7, 2.3), (25.95, 1.35), (26.7, 1.35), (26.9, 1.9), (30.2, 1.7), (30.45, 1.25), (36.1, 1.25), (36.3, 1.25), (40.9, 1.35), (41.0, 1.0), (42.8, 1.0)])

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, pt, gain, pan=0.0):
    global amb
    amb += pan_st(x * env_pts(pt), pan) * gain
r1 = np.random.default_rng(31)
NIGHT_E = [(0, 1), (6.1, 1), (6.35, 0), (12.3, 0), (12.6, 1), (22.6, 1), (22.9, 0), (30.2, 0), (30.5, 1), (36.2, 1), (36.45, 0), (42.8, 0)]
DAY_E = [(0, 0), (6.1, 0), (6.35, 0.6), (8.3, 0.6), (8.5, 1), (12.3, 1), (12.6, 0), (27.6, 0), (27.9, 0.8), (30.2, 0.8), (30.5, 0), (36.2, 0), (36.45, 1), (41, 1), (41.4, 0.5), (42.8, 0.3)]
COURT_E = [(0, 0), (22.6, 0), (22.9, 1), (27.55, 1), (27.85, 0), (42.8, 0)]
air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
bed(air(60, 500), NIGHT_E, 0.0042, -0.3); bed(air(80, 700), NIGHT_E, 0.0036, 0.3)
bed(air(70, 650), DAY_E, 0.0055, -0.35); bed(air(90, 900), DAY_E, 0.005, 0.35); bed(murmur(DUR, 1.0, 32, 12)[:N], DAY_E, 0.0052, 0.25); bed(murmur(DUR, 1.0, 33, 9)[:N], DAY_E, 0.004, -0.35)
bed(room(DUR, 34)[:N], COURT_E, 0.0045)
for j in range(26):   # far hooves everywhere in the daytime
    for (a, b_) in [(6.3, 12.3), (27.9, 30.2), (36.4, 41.6)]:
        at = a + (b_ - a) * hsh(j, int(a)); h = filt(hoof(0.6, 200 + j), 200, 1800); i = int(at * SR)
        for q in range(3):
            k = i + int(q * 0.227 * SR)
            if k + len(h) < N and at + q * 0.227 < b_: amb[:, k:k + len(h)] += pan_st(h, 1.4 * hsh(j, 3) - 0.7) * 0.0019
for j, at in enumerate([6.5, 8.6, 9.5, 11.0, 11.8, 28.0, 29.7, 36.7, 38.3, 39.6, 40.4, 41.5]):
    s_ = sparrow(1.0, j); i = int(at * SR); amb[:, i:i + len(s_)] += pan_st(s_, 1.4 * hsh(j, 8) - 0.7)[:, :N - i] * 0.0026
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
fx.y *= 2.5; amb *= 3.0
mix = np.stack([voice, voice]) * 0.95 + music * music_g * (1 - 0.38 * duckv) + fx.y * (1 - 0.42 * duckv) + amb * (1 - 0.25 * duckv)
fo = int(0.8 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')

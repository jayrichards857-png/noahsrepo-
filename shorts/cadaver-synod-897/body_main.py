# ================= POV: YOU'RE ON TRIAL (AND ALREADY DEAD): score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original. Its thread is a short chant in the Dorian mode, "sung" by synthetic low voices, with organ, lyre, frame drum,
# fiddle and church bells round it. It opens as a threat, climbs while the grave is opened, dresses the dead man like a king, goes on
# tiptoe for the deacon who has to answer for him, falls with the verdict, turns into drums for the uprising, and ends in the major.
HIP = 0.74
def hsh(i, k=0):
    h = np.sin(i * 127.1 + k * 311.7 + 0.5) * 43758.5453; return h - np.floor(h)
def ease(k): k = np.clip(k, 0, 1); return k * k * (3 - 2 * k)
def walk_steps(t0, speed, stride, a, b, off=0.0):   # footfalls of a walker who started (phase 0) at t0
    out = []; n = 1
    while True:
        at = t0 + n * stride / speed + off; n += 1
        if at > b: break
        if at >= a: out.append(at)
    return out
def swish(vel=1.0, dur=0.22, seed=3):
    r = np.random.default_rng(seed); n = int(dur * SR); k = tt(n) / dur
    return vel * norm(filt(r.standard_normal(n), 600, 5000) * np.sin(np.pi * k) ** 2)
def thud(vel=1.0, seed=7, f0=130):   # goods falling onto boards
    r = np.random.default_rng(seed); n = int(0.25 * SR); t = tt(n)
    return vel * norm(np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.6 * np.exp(-t * 40))) / SR) * np.exp(-t * 30) + 0.5 * filt(r.standard_normal(n), 200, 2600) * np.exp(-t * 45))
def boot(vel=1.0, seed=8):   # a nailed boot on York stone
    r = np.random.default_rng(seed); n = int(0.14 * SR); t = tt(n)
    x = np.sin(2 * np.pi * 95 * t) * np.exp(-t * 48) + 0.7 * filt(r.standard_normal(n), 250, 3200) * np.exp(-t * 75); i = int(0.035 * SR); x[i:] += 0.35 * filt(r.standard_normal(n - i), 1800, 7000) * np.exp(-t[:n - i] * 120)
    return vel * norm(x)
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
def clink(vel=1.0, seed=1):   # two pewter tankards meeting
    r = np.random.default_rng(seed); n = int(0.5 * SR); t = tt(n); x = sum(r.uniform(0.4, 1) * np.sin(2 * np.pi * f * r.uniform(0.98, 1.02) * t) * np.exp(-t * d) for f, d in [(1240, 16), (2110, 20), (3370, 26), (4890, 34)])
    return vel * norm(x + 0.5 * filt(r.standard_normal(n), 1200, 7000) * np.exp(-t * 120)) * np.minimum(1, t / 0.001)
def jingle(vel=1.0, seed=3):   # buckles, a sword hanger, armour plates
    r = np.random.default_rng(seed); n = int(0.22 * SR); t = tt(n); x = np.zeros(n)
    for k in range(5):
        i = int(r.uniform(0, 0.09) * SR); m = n - i; x[i:] += r.uniform(0.3, 1) * np.sin(2 * np.pi * r.uniform(2400, 6200) * t[:m]) * np.exp(-t[:m] * r.uniform(30, 60))
    return vel * norm(x)
def crowd(dur, vel=1.0, seed=8, up=1.0):   # many voices calling out: glottal buzz through moving vowels
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for k in range(26):
        f0 = r.uniform(120, 330) * up; a = r.uniform(-0.6, dur - 0.1); L = r.uniform(0.35, 1.1); e = np.clip((t - a) / 0.08, 0, 1) * np.clip((a + L - t) / 0.25, 0, 1)
        if e.max() <= 0: continue
        fr = f0 * (1 + 0.14 * np.sin(np.pi * np.clip((t - a) / L, 0, 1))) * (1 + 0.012 * np.sin(2 * np.pi * r.uniform(4, 7) * t)); s = 2 * ((np.cumsum(fr) / SR + r.uniform(0, 1)) % 1) - 1; F1, F2 = r.choice([(700, 1150), (520, 1700), (430, 900), (620, 1350)])
        x += (filt(s, F1 * 0.8, F1 * 1.25, 2) + 0.6 * filt(s, F2 * 0.85, F2 * 1.2, 2)) * e * r.uniform(0.3, 1)
    return vel * norm(x + 0.12 * np.abs(x).max() * filt(r.standard_normal(n), 400, 3000))
def wind(dur, vel=1.0, seed=10, f=520):
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = filt(r.standard_normal(n), 120, 900) + 0.5 * filt(r.standard_normal(n), f * 0.92, f * 1.08, 2) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * t + seed)); return vel * norm(x) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.45 * t + seed * 2))
def soft(vel=1.0, seed=8):   # a leather sole on marble
    r = np.random.default_rng(seed); n = int(0.13 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 84 * t) * np.exp(-t * 42) + 0.5 * filt(r.standard_normal(n), 180, 2000) * np.exp(-t * 60))
def scrape(d, vel=1.0, seed=4):   # stone dragged over stone
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); g = 0.5 + 0.5 * np.abs(filt(r.standard_normal(n), 8, 40)) / 0.05; return vel * norm(filt(r.standard_normal(n), 120, 1400) * np.clip(g, 0, 3)) * np.sin(np.pi * t / d) ** 0.6
def slam(vel=1.0, seed=6):   # an iron-barred gate thrown shut, and the lock after it
    r = np.random.default_rng(seed); n = int(1.6 * SR); t = tt(n); x = np.sin(2 * np.pi * np.cumsum(70 * (1 + 1.2 * np.exp(-t * 30))) / SR) * np.exp(-t * 7) + 0.6 * filt(r.standard_normal(n), 200, 3500) * np.exp(-t * 26)
    x += 0.35 * sum(np.sin(2 * np.pi * f * t + k) * np.exp(-t * d) for k, (f, d) in enumerate([(311, 5), (487, 6), (763, 7), (1190, 9), (1874, 12)])); return vel * norm(x) * np.minimum(1, t / 0.0008)
def rattle(d=0.5, vel=1.0, seed=3):   # dry bones settling
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n); at = 0.0
    while at < d - 0.05:
        m = int(0.04 * SR); i = int(at * SR); tm = tt(m); f = r.uniform(700, 1700); x[i:i + m] += r.uniform(0.3, 1) * np.sin(2 * np.pi * f * tm) * np.exp(-tm * 160); at += r.uniform(0.025, 0.09)
    return vel * norm(x)
fx = Bus()
def fade(x, a=0.15, r=0.3): return x * seg(len(x), a, r)
def shaped(x, pts): return x * env_pts(pts, len(x))
def steps(t0, n, dt, vol, pan=0.0, fn=boot, seed=0):
    for j in range(n): fx.add(fn(1.0, seed + j), t0 + dt * j + 0.012 * hsh(j, seed), vol, pan)
def silk(d=0.4, v=1.0, seed=60): return rustle(d, v, seed)
evs = json.load(open('events.json'))
# ---- 1. hook: robes sweep up to you, one step, a finger stabs the air; a full church holds its breath ----
for j, at in enumerate([0.10, 0.32, 0.54]): fx.add(soft(1.0, 10 + j), at, 0.030, 0.1)
fx.add(silk(0.6, 1.0, 11), 0.05, 0.014, 0.1); fx.add(swish(1.0, 0.26, 12), 0.80, 0.028, -0.2); fx.add(fade(murmur(1.9, 1.0, 13, 8), 0.2, 0.3), 0.0, 0.008, 0.0)
# ---- 2. the reveal: bones shift in the big chair ----
fx.add(rattle(0.45, 1.0, 14), 2.72, 0.012, 0.1); fx.add(creak(0.5, 1.0, 190, 15), 2.62, 0.012, 0.0); fx.add(silk(0.4, 1.0, 16), 2.75, 0.008, 0.0)
# ---- 3. Rome: a working street, geese, a hammer somewhere ----
fx.add(fade(murmur(2.0, 1.0, 17, 10), 0.3, 0.35), 3.55, 0.015, -0.2); fx.add(fade(filt(crowd(2.0, 1.0, 18, 0.85), 120, 1700), 0.3, 0.35), 3.55, 0.010, 0.25)
for at in (3.95, 4.42, 4.9): fx.add(clink(0.5, 19), at, 0.004, 0.6)
steps(3.8, 5, 0.34, 0.012, -0.4, boot, 20)
# ---- 4. the order: he rises, the arm goes up and comes down, everybody bows ----
fx.add(silk(0.5, 1.0, 24), 5.5, 0.013, 0.0); fx.add(swish(1.0, 0.3, 25), 6.24, 0.026, 0.1); fx.add(silk(0.9, 1.0, 26), 6.75, 0.012, 0.0); fx.add(jingle(0.8, 27), 6.95, 0.007, -0.5); fx.add(jingle(0.8, 28), 7.1, 0.007, 0.5)
for at, p in [(7.55, -.4), (7.7, .4)]: fx.add(soft(0.8, 29), at, 0.016, p)
# ---- 5. the grave: ropes take the weight, crumbs of mortar, a stone settling ----
fx.add(scrape(0.7, 1.0, 30), 8.46, 0.022, 0.2)
for j, at in enumerate([8.62, 8.98, 9.32, 9.64, 9.96]): fx.add(creak(0.42, 1.0, 210 + 14 * j, 31 + j), at, 0.018, -0.45 + 0.9 * (j % 2))
for j in range(7): fx.add(thud(0.6, 40 + j, 210 + 20 * (j % 3)), 8.75 + 0.19 * j + 0.05 * hsh(j, 2), 0.006, -0.5 + hsh(j, 3))
fx.add(thud(1.0, 48, 80), 10.12, 0.040, 0.0)
# ---- 6. the map ----
for at, p in [(10.44, -.3), (11.04, .3)]: fx.add(thud(0.8, 50, 240), at, 0.026, p)
fx.add(paper(0.8, 0.35), 10.36, 0.012, 0.0); fx.add(pen(0.5, 1.0, 51), 10.52, 0.008, 0.0)
# ---- 7. carried in: four pairs of feet in step, wood creaking, the crowd drawing back ----
for j in range(5): fx.add(soft(1.0, 60 + j), 11.24 + 0.235 * j, 0.034, -0.15); fx.add(soft(0.9, 70 + j), 11.27 + 0.235 * j, 0.022, 0.25)
fx.add(creak(0.5, 1.0, 160, 80), 11.4, 0.013, 0.0); fx.add(creak(0.4, 1.0, 180, 81), 11.85, 0.012, 0.1); fx.add(fade(murmur(1.1, 1.0, 82, 10), 0.2, 0.3), 11.2, 0.013, 0.0)
fx.add(fade(murmur(2.0, 1.0, 83, 7), 0.3, 0.4), 12.25, 0.008, 0.3); fx.add(creak(0.3, 1.0, 240, 830), 13.72, 0.007, -0.5); fx.add(soft(0.9, 831), 12.95, 0.016, 0.0)
# ---- 8. dressing him: the heavy silk goes over his head, brooches, then the cap ----
fx.add(silk(0.9, 1.0, 84), 14.42, 0.022, 0.0); fx.add(silk(0.5, 1.0, 85), 15.05, 0.018, 0.1); fx.add(rattle(0.3, 1.0, 86), 15.24, 0.008, 0.0)
for at in (15.55, 15.9, 16.6): fx.add(silk(0.25, 1.0, 87), at, 0.010, -0.2)
fx.add(thud(0.8, 88, 170), 16.36, 0.022, 0.0); fx.add(jingle(0.7, 89), 16.38, 0.007, 0.05)
fx.add(fade(murmur(1.2, 1.0, 832, 7), 0.2, 0.3), 17.05, 0.009, 0.2); fx.add(creak(0.3, 1.0, 170, 833), 17.62, 0.010, 0.0)
# ---- 9. the charge: a scroll snaps open, a pointed finger ----
fx.add(paper(1.0, 0.4), 18.12, 0.024, 0.2); fx.add(swish(1.0, 0.24, 90), 18.66, 0.026, -0.1); fx.add(fade(murmur(1.3, 1.0, 91, 10), 0.2, 0.3), 18.5, 0.010, 0.0)
# ---- 10. no answer: a neck gives way ----
fx.add(creak(0.4, 1.0, 230, 92), 20.24, 0.024, 0.0); fx.add(rattle(0.4, 1.0, 93), 20.44, 0.018, 0.1); fx.add(jingle(0.5, 94), 20.5, 0.005, 0.0)
# ---- 11. the deacon: nervous feet, a sleeve, a lean, a very long wait, a shrug ----
for j, at in enumerate([20.82, 21.02, 21.22, 21.42]): fx.add(soft(0.9, 95 + j), at, 0.024, -0.35)
fx.add(silk(0.4, 1.0, 100), 21.52, 0.012, -0.3); fx.add(silk(0.5, 1.0, 101), 22.72, 0.014, -0.3); fx.add(creak(0.3, 1.0, 260, 102), 23.02, 0.009, -0.2); fx.add(silk(0.4, 1.0, 103), 23.45, 0.012, -0.3); fx.add(silk(0.4, 1.0, 104), 23.9, 0.014, -0.3)
# ---- 12. guilty: the arm comes down; the benches gasp ----
fx.add(silk(0.5, 1.0, 105), 24.45, 0.013, 0.1); fx.add(swish(1.1, 0.24, 106), 25.10, 0.036, 0.1); fx.add(fade(filt(crowd(0.9, 1.0, 107, 1.1), 200, 2400), 0.04, 0.5), 25.40, 0.022, 0.0)
# ---- 13. stripped: cap off, robe on the floor ----
fx.add(jingle(0.7, 108), 26.12, 0.008, 0.1); fx.add(silk(0.5, 1.0, 109), 26.15, 0.018, 0.1); fx.add(silk(0.6, 1.0, 110), 26.78, 0.022, 0.0); fx.add(thud(0.9, 111, 150), 26.90, 0.026, 0.1); fx.add(rattle(0.35, 1.0, 112), 27.0, 0.010, 0.0)
# ---- 14. the uprising: marching feet, voices, torches ----
fx.add(fade(crowd(3.6, 1.0, 113, 0.95), 0.25, 0.4), 27.5, 0.030, -0.3); fx.add(fade(crowd(3.6, 1.0, 114, 1.05), 0.25, 0.4), 27.5, 0.030, 0.3); fx.add(fade(murmur(3.6, 1.0, 115, 12), 0.25, 0.4), 27.5, 0.018, 0.0)
for j in range(12): fx.add(boot(1.0, 120 + j), 27.62 + 0.29 * j, 0.022, -0.3 + 0.6 * (j % 2))
fx.add(crackle(3.5, 1.0, 26, 116), 27.55, 0.014, 0.4)
# ---- 15. months later: it reaches the door ----
fx.add(shaped(crowd(1.6, 1.0, 130, 0.9), [(0, 0.3), (0.5, 0.7), (1.3, 1.0), (1.6, 0.0)]), 31.05, 0.034, 0.0); fx.add(fade(crackle(1.4, 1.0, 26, 137), 0.15, 0.2), 31.05, 0.014, 0.2)   # the mob comes up the nave with torches
for j in range(9): fx.add(boot(1.0, 131 + j), 31.10 + 0.145 * j + 0.03 * hsh(j, 5), 0.016 + 0.0015 * j, -0.4 + 0.8 * hsh(j, 6))
fx.add(creak(0.3, 1.0, 200, 132), 31.55, 0.012, 0.0); fx.add(silk(0.4, 1.0, 133), 31.55, 0.014, 0.0)
# ---- 16. dragged out: the cap goes ----
fx.add(fade(crowd(1.75, 1.0, 134, 1.0), 0.15, 0.2), 32.35, 0.034, 0.0)
for j in range(7): fx.add(boot(1.0, 140 + j), 32.46 + 0.225 * j, 0.024, -0.4 + 0.8 * (j % 2))
for j in range(6): fx.add(soft(1.0, 150 + j), 32.5 + 0.26 * j, 0.022, 0.0)
fx.add(swish(0.8, 0.3, 135), 33.34, 0.016, 0.2); fx.add(thud(0.9, 136, 190), 33.92, 0.026, 0.3); fx.add(jingle(0.8, 137), 33.93, 0.009, 0.3)
# ---- 17. the cell ----
fx.add(creak(0.3, 1.0, 330, 138), 34.02, 0.014, 0.2); fx.add(slam(1.0, 139), 34.32, 0.070, 0.1); fx.add(clink(0.8, 160), 34.70, 0.012, 0.2)
for at in (34.55, 34.9): fx.add(bell(1750, 0.12, 1.0) * seg(int(0.12 * SR), 0.001, 0.08), at, 0.004, -0.4)
# ---- 18. the narrator walks the empty court; his tablet; the tomb with its candles ----
for j, at in enumerate(walk_steps(34.9, 0.62, 0.36, 35.1, 36.38)): fx.add(soft(0.9, 170 + j), at, 0.020, -0.1 + 0.2 * (j % 2))
fx.add(shaped(rustle(0.62, 1.0, 120, 900, 7000, 180), [(0, 0.2), (0.22, 1.0), (0.45, 0.6), (0.62, 0.0)]), 36.42, 0.026, 0.1); fx.add(swish(1.0, 0.3, 184), 36.60, 0.016, 0.0); fx.add(thud(1.0, 185, 150), 36.98, 0.016, -0.2)   # a vellum leaf turns and lies down
fx.add(fade(crackle(1.1, 1.0, 14, 186), 0.1, 0.2), 36.45, 0.006, 0.3); fx.add(silk(0.4, 1.0, 181), 38.35, 0.008, -0.2); fx.add(scrape(0.55, 1.0, 182), 40.30, 0.024, 0.0); fx.add(thud(1.0, 183, 66), 40.82, 0.044, 0.0)
# ---- the lettering: a quiet stylus on wax ----
for e in evs:
    k = e['kind']; at = e['t']
    if k == 'tick': fx.add(click(1.0, 0.012, 1300, 5000), at, 0.010, -0.4)
    elif k in ('hdr', 'chip'): fx.add(pen(0.22, 1.0, int(at * 10)), at, 0.006, 0.0)
fx.y = reverb(fx.y, 2.0, 0.18, seed=7)
FXENV = [(0, 1.7), (11.1, 1.7), (11.3, 1.2), (12.2, 1.2), (12.4, 1.8), (27.4, 1.8), (27.6, 1.0), (34.6, 1.0), (35.0, 2.2), (40.2, 2.2), (40.4, 1.2), (43.6, 1.2)]
fx.y *= env_pts(FXENV)

# ================= MUSIC =================
music = np.zeros((2, N))
def put(x, at, gain=1.0, pan=0.0, bus=None):
    bus = music if bus is None else bus
    i = int(round(at * SR)); st = pan_st(x, pan) if x.ndim == 1 else x
    if i < 0: st = st[:, -i:]; i = 0
    L = min(st.shape[1], N - i)
    if L > 0: bus[:, i:i + L] += gain * st[:, :L]
def bassoon(f, dur, vel=0.25):
    n = int((dur + 0.06) * SR); t = tt(n); ph = 2 * np.pi * f * np.cumsum(1 + 0.004 * np.sin(2 * np.pi * 5 * t)) / SR
    x = 0.7 * np.sin(ph) + np.sin(2 * ph) + 0.9 * np.sin(3 * ph) + 0.55 * np.sin(4 * ph) + 0.35 * np.sin(5 * ph) + 0.2 * np.sin(6 * ph) + 0.12 * np.sin(8 * ph)
    return vel * norm(filt(x, 60, 1900, 2)) * np.minimum(1, t / 0.018) * np.clip((dur + 0.06 - t) / 0.06, 0, 1)
def tremolo(notes, dur, vel=0.2, rate=11, bright=1700, att=0.3, rel=0.3): x = strings(notes, dur, vel, att, rel, bright); return x * (0.62 + 0.38 * np.sin(2 * np.pi * rate * tt(len(x))))
def bdrum(vel=1.0):
    n = int(0.6 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(52 * (1 + 1.2 * np.exp(-t * 30))) / SR) * np.exp(-t * 7) + 0.2 * filt(nz(n), 50, 400) * np.exp(-t * 30))
def line(seq, fn, **k):
    for nm, at, d in seq: fn(nm, at, d, **k)
def fiddle(f, dur, vel=0.2, bow=1.0, bright=4200):   # a gut-strung country fiddle: a quick scoop, a biting bow, hardly any vibrato
    n = int((dur + 0.05) * SR); t = tt(n); fr = f * 2 ** (-0.35 * np.exp(-t / 0.018) / 12) * (1 + 0.0035 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - 0.16) / 0.15, 0, 1)); ph = np.cumsum(fr) / SR
    s = (2 * (ph % 1) - 1) + 0.6 * (2 * ((ph * 1.0017 + 0.3) % 1) - 1) + 0.10 * bow * filt(nz(n), 1500, 7000) * (0.4 + np.exp(-t * 25)); x = 0.55 * filt(s, 180, 1000, 2) + 0.5 * filt(s, 380, 620, 2) + 0.35 * filt(s, 1900, 3400, 2) + 0.18 * filt(s, 900, bright, 2)
    return vel * 0.27 * x / (np.sqrt((x ** 2).mean()) + 1e-9) * np.minimum(1, t / 0.012) * (0.72 + 0.28 * np.exp(-t * 9)) * np.clip((dur + 0.05 - t) / 0.05, 0, 1)
def recorder(f, dur, vel=0.2):
    n = int((dur + 0.05) * SR); t = tt(n); ph = 2 * np.pi * np.cumsum(f * (1 - 0.012 * np.exp(-t / 0.02)) * (1 + 0.0028 * np.sin(2 * np.pi * 5 * t) * np.clip((t - 0.2) / 0.2, 0, 1))) / SR
    x = np.sin(ph) + 0.10 * np.sin(2 * ph) + 0.14 * np.sin(3 * ph) + 0.03 * np.sin(5 * ph) + 0.05 * filt(nz(n), 1500, 6000) * (0.5 + 2 * np.exp(-t * 45)); return vel * norm(x) * np.minimum(1, t / 0.02) * np.clip((dur + 0.05 - t) / 0.05, 0, 1)
def lute(f, dur=1.6, vel=0.2): x = pluck(f, dur, 0.30, 0.9955); return vel * norm(filt(x + 0.35 * pluck(f * 2.003, dur, 0.2, 0.992)[:len(x)], 90, 4200, 2)) * seg(len(x), 0.001, 0.25)
def organ(notes, dur, vel=0.2, rel=0.35):   # a small chamber organ: stopped 8 foot, 4 foot, a little chiff
    n = int((dur + rel) * SR); t = tt(n); x = np.zeros(n)
    for nm in notes:
        f = hz(nm); x += np.sin(2 * np.pi * f * t) + 0.16 * np.sin(2 * np.pi * 3 * f * t) + 0.42 * np.sin(2 * np.pi * 2.001 * f * t) + 0.10 * np.sin(2 * np.pi * 4 * f * t) + 0.10 * filt(nz(n), f * 2, f * 6, 2) * np.exp(-t * 40)
    return vel * norm(x) * np.minimum(1, t / 0.05) * np.clip((dur + rel - t) / rel, 0, 1)
def tabor(vel=1.0, hi=False, seed=1):   # a small rope drum with a gut snare
    n = int(0.28 * SR); t = tt(n); f = 190 if hi else 118; return vel * norm(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 50))) / SR) * np.exp(-t * 17) + 0.35 * filt(nz(n), 900, 5000) * np.exp(-t * 38)) * np.minimum(1, t / 0.0015)
def field(vel=1.0):   # the deep side drum of a marching company
    n = int(0.45 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(98 * (1 + 0.6 * np.exp(-t * 40))) / SR) * np.exp(-t * 11) + 0.5 * filt(nz(n), 500, 4200) * np.exp(-t * 26)) * np.minimum(1, t / 0.0015)
def voices(notes, dur, vel=0.2, att=0.12, rel=0.35, vowel='o', n_v=4, seed=1):   # low voices in unison: a soft buzz through two vowel resonances, each singer a little off the others
    r = np.random.default_rng(seed); n = int((dur + rel) * SR); t = tt(n); x = np.zeros(n); F1, F2 = {'o': (430, 820), 'a': (680, 1120), 'u': (330, 700), 'e': (440, 1750)}[vowel]
    for nm in notes:
        f = hz(nm) if isinstance(nm, str) else nm; s = np.zeros(n)
        for _ in range(n_v): fr = f * (1 + r.normal(0, 0.003)) * (1 + 0.005 * np.sin(2 * np.pi * r.uniform(4.6, 5.6) * t + r.uniform(0, 6)) * np.clip((t - 0.15) / 0.3, 0, 1)) * (1 - 0.02 * np.exp(-t / 0.05)); s += 2 * ((np.cumsum(fr) / SR + r.random()) % 1) - 1
        x += 0.5 * filt(s, None, 380, 2) + filt(s, F1 * 0.75, F1 * 1.3, 2) + 0.5 * filt(s, F2 * 0.85, F2 * 1.18, 2) + 0.10 * filt(s, 2200, 3100, 2)
    return vel * norm(x) * np.minimum(1, t / att) * np.clip((dur + rel - t) / rel, 0, 1)
def frame(vel=1.0, seed=1):   # a big goatskin frame drum
    r = np.random.default_rng(seed); n = int(0.6 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(76 * (1 + 0.5 * np.exp(-t * 34))) / SR) * np.exp(-t * 8) + 0.25 * filt(r.standard_normal(n), 200, 2200) * np.exp(-t * 34)) * np.minimum(1, t / 0.0015)
def chant(seq, t0, vel=0.2, vowel='o', octs=(0,), pan=0.0):
    at = t0
    for j, (nm, d) in enumerate(seq):
        if nm: put(voices([hz(nm) * 2 ** o for o in octs], d * 0.96, vel, 0.07, 0.16, vowel, 4, 200 + j), at, 1.0, pan)
        at += d
low = lambda ch, at, d, v=0.2, vw='o', a=0.15, r=0.4: put(voices(ch, d, v, a, r, vw, 3, int(at * 7)), at)
org = lambda ch, at, d, v=0.12, r=0.4: put(organ(ch, d, v, r), at)
# ---- hook: a bell, low voices closing in; the finger lands on "trial" ----
put(bigben(hz('D3'), 3.0, 0.34), 0.02); low(['D2', 'A2'], 0.0, 1.9, 0.27, 'u', 0.05); chant([('D3', .24), ('F3', .24), ('G3', .24), ('F3', .3)], 0.05, 0.22, 'o')
put(frame(0.5, 1), 0.02); put(frame(0.55, 2), 1.08); low(['D2', 'Ab2', 'D3'], 1.08, 0.75, 0.30, 'a', 0.03); put(tremolo(['D3', 'Eb3'], 0.9, 0.12, 10, 1500, 0.2, 0.2), 1.1)
# ---- already dead: the floor drops out ----
put(boom(2.0, 0.55), 2.64); low(['D2', 'Eb2'], 1.98, 0.62, 0.20, 'u', 0.3, 0.1); low(['D2', 'A2', 'Bb2', 'D3'], 2.64, 0.75, 0.26, 'u', 0.05, 0.5); put(fiddle(hz('Eb5'), 0.8, 0.07, 1.0, 3000), 2.66, 1.0, 0.3); put(bigben(hz('Bb2'), 2.0, 0.22), 2.64)
# ---- Rome: a lyre and a hand drum ----
Q = 0.16
for j, nm in enumerate(['D3', 'A3', 'D4', 'F4', 'E4', 'D4', 'C4', 'A3', 'C4', 'D4', 'A3']):
    put(lute(hz(nm), 1.0, 0.26), 3.68 + Q * j, 1.0, -0.25)
    if j % 4 in (0, 3): put(tabor(0.20, j % 4 == 3, j), 3.68 + Q * j, 1.0, 0.25)
low(['D2', 'A2'], 3.66, 1.6, 0.13, 'o')
# ---- the order: the chant, walking pace, over an organ; a blow on "ordered" ----
org(['D2', 'A2', 'D3'], 5.42, 2.9, 0.15); chant([('D3', .30), ('D3', .20), ('F3', .34), ('G3', .22), ('A3', .55), ('G3', .22), ('F3', .22), ('G3', .22), ('E3', .30), ('D3', .45)], 5.45, 0.25, 'o')
put(frame(0.45, 3), 5.45); put(frame(0.65, 4), 6.28); put(brass(['D2', 'A2', 'D3'], 0.6, 0.18, 0.03, 0.3, 1200), 6.28)
for at in (6.95, 7.25, 7.6, 8.1): put(frame(0.24, 5), at)
# ---- the grave: up one half-step at a time with the ropes ----
for j, ch in enumerate([['D2', 'A2'], ['Eb2', 'Bb2'], ['E2', 'B2'], ['F2', 'C3'], ['F#2', 'C#3']]): at = 8.5 + 0.335 * j; put(strings(ch, 0.36, 0.20 + 0.02 * j, 0.05, 0.12, 1000), at); put(frame(0.20 + 0.05 * j, j), at); put(lute(hz(ch[1]) * 2, 0.6, 0.16), at + 0.17, 1.0, 0.3)
put(tremolo(['D4', 'Eb4'], 1.75, 0.10, 11, 1800, 1.1, 0.12), 8.5, 1.0, 0.2); low(['G2', 'D3'], 10.14, 0.3, 0.22, 'a', 0.04, 0.2)
# ---- the map: the lyre runs down the road ----
for j, nm in enumerate(['D5', 'C5', 'A4', 'G4', 'F4', 'E4', 'D4']): put(lute(hz(nm), 0.9, 0.24), 10.42 + 0.1 * j, 1.0, -0.3 + 0.1 * j)
# ---- carried in ----
for j in range(4): put(frame(0.42 if j % 2 == 0 else 0.22, 8), 11.27 + 0.235 * j)
low(['D2', 'A2', 'F3'], 11.26, 0.95, 0.26, 'u', 0.06); put(bigben(hz('A2'), 2.0, 0.24), 11.28)
# ---- "but this wasn't a normal trial": an odd little figure ----
for j, nm in enumerate(['D2', '', 'F2', '', 'Ab2', 'G2', '', 'C#3', '', 'D3']):
    if nm: put(pizz(hz(nm) * 2, 0.26), 12.3 + 0.19 * j, 1.0, -0.2)
put(strings(['D3', 'F3'], 1.7, 0.10, 0.3, 0.3, 1200), 12.3); put(bassoon(hz('Ab2'), 0.24, 0.16), 13.02, 1.0, 0.2); put(bassoon(hz('G2'), 0.34, 0.16), 13.40, 1.0, 0.2)
# ---- robes: grand, gilded, entirely wrong ----
for at, ch, d in [(14.28, ['D2', 'A2', 'D3', 'F3'], .85), (15.22, ['C2', 'G2', 'E3', 'G3'], .55), (15.84, ['Bb1', 'F2', 'D3', 'F3'], .46), (16.36, ['A1', 'E2', 'C#3', 'A3'], .62)]: low(ch, at, d, 0.25, 'a', 0.08, 0.2); org(ch, at, d, 0.13, 0.2); put(frame(0.26, 9), at)
chant([('A3', .46), ('F3', .46), ('G3', .3), ('E3', .32), ('F3', .26), ('D3', .26), ('E3', .62)], 14.28, 0.16, 'a', (1,), 0.2)
# ---- the throne ----
put(brass(['D2', 'A2', 'D3', 'F3'], 0.9, 0.22, 0.03, 0.4, 1500), 17.60); low(['D2', 'A2', 'D3', 'A3'], 17.02, 1.25, 0.28, 'a', 0.2, 0.3); org(['D2', 'A2', 'D3', 'F3', 'A3'], 17.02, 1.15, 0.15); put(frame(0.6, 10), 17.60); put(bigben(hz('D3'), 2.4, 0.24), 17.60)
# ---- the charge: a climbing accusation, then nothing ----
for j, nm in enumerate(['D4', 'E4', 'F4', 'G4', 'Ab4', 'A4', 'Bb4', 'C#5']): put(fiddle(hz(nm), 0.14, 0.12 + 0.008 * j), 18.2 + 0.15 * j, 1.0, 0.25); put(frame(0.13 + 0.03 * j, j), 18.2 + 0.15 * j)
put(tremolo(['D3', 'Ab3'], 1.15, 0.15, 12, 1600, 0.5, 0.06), 18.2); low(['D2', 'Ab2'], 19.42, 1.0, 0.15, 'u', 0.3, 0.3)
put(pizz(hz('D3'), 0.26), 20.50, 1.0, 0.1); put(bassoon(hz('Ab2'), 0.14, 0.18), 20.62, 1.0, 0.15)
# ---- the deacon: on tiptoe; stops to listen; tries again; gives up ----
E = 0.17
for j, nm in enumerate(['D3', 'A3', 'F3', 'A3', 'E3', 'Bb3', 'C#3', 'A3', 'D3', 'F3', 'A3']):
    put(pizz(hz(nm), 0.27), 20.86 + E * j, 1.0, -0.25)
    if j % 2 == 0: put(tabor(0.10, True, j), 20.86 + E * j, 1.0, 0.3)
line([('D3', 21.20, .15), ('F3', 21.37, .15), ('E3', 21.54, .26), ('C#3', 21.88, .15), ('E3', 22.05, .15), ('D3', 22.22, .30)], lambda nm, at, d: put(bassoon(hz(nm), d, 0.20), at, 1.0, 0.15))
put(strings(['A4'], 0.75, 0.06, 0.2, 0.1, 2200), 22.78, 1.0, 0.2)   # the wait
line([('F3', 23.88, .13), ('E3', 24.04, .13), ('C#3', 24.18, .20)], lambda nm, at, d: put(bassoon(hz(nm), d, 0.18), at, 1.0, 0.15))
# ---- guilty: a roll, and the whole choir ----
for j in range(11): put(frame(0.10 + 0.032 * j, j), 24.42 + 0.078 * j)
put(tremolo(['D3', 'Eb3', 'A3'], 0.86, 0.16, 13, 2000, 0.7, 0.03), 24.42)
put(boom(2.0, 0.6), 25.30); low(['D2', 'A2', 'D3', 'F3', 'A3'], 25.30, 0.75, 0.38, 'a', 0.025, 0.4); put(brass(['D2', 'A2', 'F3'], 0.6, 0.25, 0.02, 0.35, 1700), 25.30); put(bigben(hz('D3'), 2.6, 0.30), 25.30)
# ---- stripped: the chant upside down, falling ----
chant([('A3', .30), ('G3', .24), ('F3', .30), ('E3', .24), ('D3', .5)], 26.0, 0.20, 'o'); low(['Bb1', 'F2'], 26.0, 0.85, 0.20, 'u'); low(['A1', 'E2'], 26.9, 0.6, 0.20, 'u', 0.1, 0.2); put(frame(0.35, 11), 26.9)
# ---- the uprising: drums, the chant shouted, a rough fiddle ----
R = 0.145
def march(a, b, v):
    j = 0
    while a + R * j < b:
        g = [1, 0, .45, .55, .9, 0, .5, .3][j % 8]
        if g: put(frame(0.50 * g * v, j % 5), a + R * j); put(tabor(0.22 * g * v, j % 8 in (3, 7), j), a + R * j, 1.0, 0.3)
        if j % 8 in (0, 4): put(field(0.24 * v), a + R * j, 1.0, -0.3)
        j += 1
march(27.62, 31.0, 1.0)
chant([('D3', .29), ('D3', .145), ('F3', .29), ('G3', .145), ('A3', .58), ('C4', .29), ('A3', .29), ('G3', .29), ('F3', .29), ('G3', .29), ('A3', .44)], 27.62, 0.27, 'a', (0,))
line([('D4', 28.20, .28), ('F4', 28.49, .14), ('G4', 28.64, .14), ('A4', 28.78, .42), ('G4', 29.22, .14), ('A4', 29.36, .14), ('C5', 29.51, .42), ('A4', 29.94, .28), ('D5', 30.23, .6)], lambda nm, at, d: put(fiddle(hz(nm), d, 0.15), at, 1.0, 0.25))
put(brass(['D2', 'A2', 'D3'], 0.5, 0.20, 0.03, 0.25, 1500), 29.56); put(brass(['F2', 'C3', 'A3'], 0.6, 0.20, 0.03, 0.25, 1500), 30.38); low(['D2', 'A2'], 27.62, 3.2, 0.16, 'o')
# ---- months later: a held breath, blows on the door ----
put(tremolo(['D3', 'Eb3'], 1.25, 0.15, 12, 1500, 0.3, 0.1), 31.08); low(['D2', 'Ab2'], 31.08, 1.2, 0.18, 'u', 0.2, 0.15)
for at in (31.42, 31.86, 32.24): put(frame(0.5, 12), at)
# ---- overthrown ----
march(32.44, 33.95, 1.1); chant([('A3', .29), ('G3', .145), ('F3', .29), ('E3', .3), ('D3', .45)], 32.44, 0.27, 'a'); put(brass(['D2', 'Ab2', 'D3'], 0.5, 0.25, 0.02, 0.2, 1700), 33.48); put(tremolo(['F4', 'Ab4'], 1.4, 0.09, 13, 2200, 0.6, 0.1), 32.44)
# ---- the cell: the door ends it ----
put(boom(1.6, 0.35), 34.34); low(['D2'], 34.4, 0.6, 0.15, 'u', 0.2, 0.4)
# ---- the Cadaver Synod: the lyre has the chant now ----
V = 0.21
for j, nm in enumerate(['D3', 'A3', 'F4', 'G4', 'A4', 'G4', 'F4', 'E4', 'D4', 'A3', 'C4', 'D4']): put(lute(hz(nm), 1.3, 0.25), 35.1 + V * j, 1.0, -0.25)
low(['D2', 'A2'], 35.02, 1.5, 0.16, 'u', 0.3); low(['Bb1', 'F2', 'D3'], 36.56, 1.0, 0.22, 'o', 0.1, 0.35); put(bigben(hz('Bb2'), 2.2, 0.20), 36.58); put(frame(0.3, 13), 36.58)
# ---- one of the strangest trials in history: tiptoe and chant together ----
for j, nm in enumerate(['G2', 'D3', 'Bb3', 'D3', 'A2', 'E3', 'C#4', 'E3', 'D3', 'A3', 'F3', 'A3', 'D3', 'A3']): put(pizz(hz(nm), 0.22), 37.66 + 0.19 * j, 1.0, -0.25)
line([('D4', 37.70, .36), ('F4', 38.08, .36), ('G4', 38.46, .18), ('E4', 38.65, .36), ('F4', 39.04, .36), ('D4', 39.42, .75)], lambda nm, at, d: put(recorder(hz(nm), d, 0.15), at, 1.0, 0.25))
low(['G2', 'D3'], 37.66, 0.75, 0.15, 'o'); low(['A2', 'E3'], 38.44, 0.7, 0.15, 'o'); low(['D2', 'A2'], 39.2, 1.1, 0.16, 'o', 0.12, 0.3)
# ---- buried again: the chant comes home, in the major ----
for at, ch, d in [(40.42, ['G2', 'D3', 'B3'], .78), (41.24, ['A2', 'E3', 'C#4'], .72), (42.0, ['D2', 'A2', 'D3', 'F#3', 'A3'], 1.5)]: low(ch, at, d, 0.27, 'a', 0.12, 0.35); org(ch, at, d, 0.15, 0.4)
chant([('D4', .40), ('B3', .40), ('C#4', .38), ('E4', .38), ('D4', 1.4)], 40.42, 0.13, 'a', (0,), 0.2)
put(bigben(hz('D3'), 3.0, 0.26), 40.84); put(bigben(hz('A2'), 2.4, 0.24), 42.0)
for j, nm in enumerate(['D3', 'A3', 'D4', 'F#4', 'A4', 'D5']): put(lute(hz(nm), 1.5, 0.20), 42.02 + 0.09 * j, 1.0, -0.3 + 0.1 * j)
music = reverb(music, 2.8, 0.26, seed=5)
MENV = [(0, 1), (43.6, 1)]
music *= env_pts(MENV)

# ================= AMBIENCE =================
amb = np.zeros((2, N)); T = tt(N)
def bed(x, spans, gain, pan=0.0):   # spans: [(start, end, level), ...], each with short fades
    global amb
    e = np.zeros(N)
    for a, b, l in spans: e = np.maximum(e, l * np.clip((T - a) / 0.25, 0, 1) * np.clip((b - T) / 0.25, 0, 1))
    amb += pan_st(x * e, pan) * gain
r1 = np.random.default_rng(31); air = lambda lo, hi: norm(filt(r1.standard_normal(N), lo, hi) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * T + r1.uniform(0, 6))))
IN = [(-0.3, 3.8, 1), (5.3, 8.5, 1), (11.2, 27.7, 1), (31.0, 34.1, 1), (34.9, 40.5, 1)]; bed(air(60, 420), IN, 0.0060, 0.2); bed(room(DUR, 34)[:N], IN, 0.0055, -0.2)
TB = [(8.35, 10.45, 1), (40.25, 43.9, .8)]; bed(air(50, 260), TB, 0.0085)
OUT = [(3.55, 5.5, 1), (27.45, 31.2, 1)]; bed(air(70, 650), OUT, 0.0060, -0.35); bed(air(90, 1000), OUT, 0.0050, 0.35)
bed(wind(DUR, 1.0, 35)[:N], [(33.95, 35.1, 1)], 0.0070, 0.1)
bed(crackle(DUR, 1.0, 12, 33)[:N], [(-0.3, 3.7, .4), (5.3, 11.4, .6), (12.2, 27.6, .35), (33.95, 35.1, .8), (40.2, 43.9, .7)], 0.0060, -0.3)
amb = reverb(amb, 2.0, 0.2, seed=9)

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
fx.y *= 2.5; amb *= 4.2
mix = np.stack([voice, voice]) * 0.95 + music * music_g * (1 - 0.38 * duckv) + fx.y * (1 - 0.42 * duckv) + amb * (1 - 0.25 * duckv)
fo = int(1.0 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = np.abs(mix).max(); mix *= 0.89 / pk
print(f'voice {v_db:.1f} dB  music {m_db:.1f} dB (gain {20*np.log10(music_g):.1f})  fx {level(fx.y):.1f}  amb {level(amb):.1f}  peak {pk:.2f}')
pcm = np.clip(mix.T, -1, 1).astype(np.float32).tobytes()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=pcm, check=True)
print('wrote mix_raw.wav')


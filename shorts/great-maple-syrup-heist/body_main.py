# ================= THE GREAT MAPLE SYRUP HEIST (Quebec, 2011-2012): score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is an original playful-suspense heist piece in A minor at 100 bpm: a sneaky pizzicato walking bass, ticking
# woodblock and brushes, low string stabs and a short "heist" motif (A C E D# E B, C B A). The hook creeps under a high
# tremolo; the siphon and the hose get comic celesta plinks; the reserve opens into a wide, warm C-major string chord;
# the night jobs ride a growing groove (pizzicato ostinato, brushes, string stabs, timpani on the bar); three bottle plinks
# stop the band before it slams back in for the trucks; a music-box arpeggio speeds through the seasons; the inspector
# climbs over a ticking tremolo, the hollow drum lands on a hit, the police get low brass; the vanishing barrels get a
# falling celesta cascade; the sugar bush is warm piano; the title states the motif in A major on horns and strings.
# Sound effects follow the scene's own numbers (walk strides, the forklift's lift and moves, the pallet set-down, the pump
# and hose, the trucks' passing, the inspector's steps and the tipping drum, the drums' vanishing wave) and the overlay's
# event list (events.json).
BEAT = 60 / 100
def hsh(i, k=0):
    h = np.sin(i * 127.1 + k * 311.7 + 0.5) * 43758.5453; return h - np.floor(h)
def ease(k): k = np.clip(k, 0, 1); return k * k * (3 - 2 * k)
def rngd(t, a, b): return np.clip((t - a) / (b - a), 0, 1)

# ---------------- SFX for this short ----------------
def tick(vel=1.0):
    n = int(0.03 * SR); t = tt(n); x = np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 260) + 0.4 * filt(nz(n), 3000, 9000) * np.exp(-t * 400)
    return vel * norm(x)
def motor(dur, f_pts, vel=1.0, seed=1):   # an electric forklift: a motor whine that follows the speed, gear hum, tyre hiss
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); f = env_pts(f_pts, n)
    ph = np.cumsum(f) / SR; x = 0.5 * np.sin(2 * np.pi * ph) + 0.25 * np.sin(2 * np.pi * 2 * ph) + 0.12 * np.sin(2 * np.pi * 3.01 * ph)
    x += 0.5 * filt(r.standard_normal(n), 300, 2500) * (f / max(1, f.max()))
    return vel * norm(x)
def hydraulic(dur, vel=1.0, seed=2, up=True):   # the mast lifting: a pump whine climbing, oil hiss, a few clanks of the chains
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); k = t / dur
    f = (420 + 260 * k) if up else (520 - 120 * k); ph = np.cumsum(f * np.ones(n)) / SR
    x = 0.5 * np.sin(2 * np.pi * ph) + 0.3 * np.sign(np.sin(2 * np.pi * ph * 0.5)) * 0.2 + 0.5 * filt(r.standard_normal(n), 1500, 6000)
    x *= np.minimum(1, k * 12) * np.minimum(1, (1 - k) * 12)
    for j in range(int(dur * 3)):
        i = int(r.uniform(0.05, 0.95) * n); m = int(0.05 * SR); x[i:i + m] += 0.4 * filt(r.standard_normal(m), 800, 5000)[:max(0, min(m, n - i))] * np.exp(-tt(m) * 80)[:max(0, min(m, n - i))]
    return vel * norm(x)
def clunk(vel=1.0, seed=3, f=140):   # a loaded pallet set down on a steel rack / drums knocking: a dull thud and a short ring
    r = np.random.default_rng(seed); n = int(0.5 * SR); t = tt(n)
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 40))) / SR) * np.exp(-t * 18) + 0.5 * filt(r.standard_normal(n), 200, 2500) * np.exp(-t * 40)
    for fr, d in [(620, 9), (1130, 12), (1710, 16)]: x += 0.18 * np.sin(2 * np.pi * fr * t) * np.exp(-t * d)
    return vel * norm(x) * np.minimum(1, t / 0.001)
def drum_boom(vel=1.0, seed=4, empty=True):   # a steel drum knocked: full = a dull thump; empty = a hollow ringing boom
    r = np.random.default_rng(seed); n = int((1.6 if empty else 0.4) * SR); t = tt(n)
    if empty:
        x = np.zeros(n)
        for fr, d, a in [(92, 2.2, 1.0), (184, 3.0, 0.6), (251, 3.6, 0.5), (377, 4.5, 0.35), (612, 6, 0.25), (930, 8, 0.15)]: x += a * np.sin(2 * np.pi * fr * r.uniform(0.98, 1.02) * t) * np.exp(-t * d)
        x += 0.4 * filt(r.standard_normal(n), 300, 4000) * np.exp(-t * 60)
    else: x = np.sin(2 * np.pi * 70 * t) * np.exp(-t * 22) + 0.4 * filt(r.standard_normal(n), 100, 900) * np.exp(-t * 30)
    return vel * norm(x) * np.minimum(1, t / 0.001)
def step_metal(vel=1.0, seed=5):   # a boot on a drum lid: a thin tinny thump
    r = np.random.default_rng(seed); n = int(0.25 * SR); t = tt(n)
    x = 0.8 * np.sin(2 * np.pi * r.uniform(180, 230) * t) * np.exp(-t * 26) + 0.5 * filt(r.standard_normal(n), 400, 4000) * np.exp(-t * 60)
    for fr in (780, 1260): x += 0.12 * np.sin(2 * np.pi * fr * r.uniform(0.97, 1.03) * t) * np.exp(-t * 20)
    return vel * norm(x)
def wobble(dur, vel=1.0, seed=6):   # a drum rocking on its rim: a rolling grind with knocks, speeding up as it settles
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = 0.3 * filt(r.standard_normal(n), 200, 2000) * np.exp(-t * 1.5)
    at = 0.0; gap = 0.26
    while at < dur - 0.1 and gap > 0.035:
        i = int(at * SR); b = drum_boom(0.5 * np.exp(-at * 1.4), int(r.integers(1000)), True)[:int(0.5 * SR)]; L = min(len(b), n - i); x[i:i + L] += b[:L]; at += gap; gap *= 0.78
    return vel * norm(x)
def gurgle(dur, vel=1.0, seed=7, thick=True):   # syrup pulled through a hose: low, slow glugs over a wet rush
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = 0.35 * filt(r.standard_normal(n), 100, 900 if thick else 2500)
    at = 0.05
    while at < dur - 0.2:
        i = int(at * SR); m = int(0.18 * SR); tm = tt(m); f = (110 if thick else 260) * r.uniform(0.8, 1.3) * (1 + 0.8 * tm / 0.18)
        x[i:i + m] += (0.9 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tm * 16))[:max(0, min(m, n - i))]; at += r.uniform(0.12, 0.3) if thick else r.uniform(0.05, 0.12)
    return vel * norm(x)
def pump_hum(dur, vel=1.0, seed=8):   # a small transfer pump: 60 Hz hum with a rattling top
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    x = np.sin(2 * np.pi * 120 * t) + 0.5 * np.sin(2 * np.pi * 240 * t) + 0.2 * np.sin(2 * np.pi * 360 * t) + 0.3 * filt(r.standard_normal(n), 900, 4000) * (0.6 + 0.4 * np.sin(2 * np.pi * 30 * t))
    return vel * norm(x) * np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.15)
def pour(dur, vel=1.0, seed=9, f0=420, f1=900):   # water from a hose into a drum: splash noise plus a resonance that rises as it fills
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); k = t / dur; fc = f0 + (f1 - f0) * k
    x = filt(r.standard_normal(n), 400, 7000) * (0.7 + 0.3 * r.random(n) ** 4)
    y = np.zeros(n)
    for c in np.geomspace(f0 * 0.9, f1 * 1.1, 7): y += filt(x, c * 0.9, c * 1.1, 2) * np.exp(-((np.log(fc / c)) / 0.18) ** 2)
    return vel * norm(0.6 * x + 1.2 * y) * np.minimum(1, t / 0.08)
def diesel(dur, vel=1.0, seed=10, rpm=900, lp=900):   # a truck's diesel: firing pulses through a low-passed body
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); fp = rpm / 60 * 3
    pulses = (np.sin(2 * np.pi * fp * t + 0.3 * np.sin(2 * np.pi * 0.7 * t)) > 0.6).astype(float)
    x = filt(pulses + 0.4 * r.standard_normal(n), 30, lp) + 0.2 * filt(r.standard_normal(n), 1200, 4000)
    return vel * norm(x)
def road(dur, vel=1.0, seed=11):   # tyres on a wet, snowy highway
    r = np.random.default_rng(seed); n = int(dur * SR); return vel * norm(filt(r.standard_normal(n), 200, 3500) + 0.6 * filt(r.standard_normal(n), 40, 200))
def siren(dur, vel=1.0):   # a short police "whoop" pair (yelp)
    n = int(dur * SR); t = tt(n); f = 650 + 700 * np.abs(np.sin(np.pi * t / 0.55)); ph = np.cumsum(f) / SR
    x = np.sign(np.sin(2 * np.pi * ph)) * 0.4 + np.sin(2 * np.pi * ph); return vel * norm(filt(x, 300, 4000)) * np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.1)
def radio(dur, vel=1.0, seed=12):   # a police radio: squelch, then band-limited garble with syllable rhythm
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); x = filt(r.standard_normal(n), 500, 2800) * (0.4 + 0.6 * (np.sin(2 * np.pi * 4.3 * t + 3 * np.sin(2 * np.pi * 1.1 * t)) > 0.1))
    x *= (0.6 + 0.4 * np.sin(2 * np.pi * 180 * t)); sq = int(0.12 * SR); x[:sq] = filt(r.standard_normal(sq), 1500, 6000) * 1.4; x[-sq:] = filt(r.standard_normal(sq), 1500, 6000) * 1.2
    return vel * norm(x)
def sparkle(vel=1.0, seed=13):   # a drum vanishing: a soft airy "fft" and a tiny high chime
    r = np.random.default_rng(seed); n = int(0.4 * SR); t = tt(n); f = r.choice([1760, 2093, 2637, 3136])
    return vel * norm(0.6 * filt(r.standard_normal(n), 3000, 10000) * np.exp(-t * 14) + 0.5 * np.sin(2 * np.pi * f * t) * np.exp(-t * 9))
def clink(vel=1.0, seed=14, f=2900):   # glass bottles touching
    r = np.random.default_rng(seed); n = int(0.5 * SR); t = tt(n); x = sum(a * np.sin(2 * np.pi * f * m * r.uniform(0.99, 1.01) * t) * np.exp(-t * d) for m, a, d in [(1, 1, 9), (2.71, 0.4, 14), (5.1, 0.2, 20)])
    return vel * norm(x + 0.2 * filt(r.standard_normal(n), 4000, 12000) * np.exp(-t * 200))
def drip(vel=1.0, seed=12, f=None):   # a drop of sap landing in a half-full bucket
    r = np.random.default_rng(seed); n = int(0.25 * SR); t = tt(n); f = f or r.uniform(900, 1400)
    return vel * norm(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.6 * np.exp(-t * 40))) / SR) * np.exp(-t * 26) + 0.3 * filt(r.standard_normal(n), 2000, 7000) * np.exp(-t * 90))
def wind(dur, seed=10, gust=0.2, lo=80, hi=1400):
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    k = max(4, int(dur * gust)); lfo = np.interp(t, np.linspace(0, dur, k + 2), r.uniform(0.25, 1, k + 2))
    return norm(filt(r.standard_normal(n), lo, hi) * lfo + 0.3 * filt(r.standard_normal(n), 2000, 6000) * lfo ** 2)
def roomtone(dur, seed=20):   # a big steel warehouse at night: ventilation rumble and the 120 Hz buzz of the high-bay lamps
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    return norm(filt(r.standard_normal(n), 30, 300) + 0.15 * np.sin(2 * np.pi * 120 * t) + 0.06 * np.sin(2 * np.pi * 240 * t) + 0.1 * filt(r.standard_normal(n), 2000, 5000))
def walk_steps(t0, speed, stride, a, b, off=0.0):   # footfalls of a walker who started (phase 0) at t0
    out = []; n = 1
    while True:
        at = t0 + n * stride / speed + off; n += 1
        if at > b: break
        if at >= a: out.append(at)
    return out

fx = Bus()
STR = lambda k: 2 * 0.74 * np.sin(0.48 * k)
# ---- 1. hook (0 - 3.25): the forklift rolls down the aisle (3.9 m in 3.25 s), the thief walks ahead with a flashlight ----
fx.add(motor(3.4, [(0, 380), (3.4, 400)], 1.0, 1), 0.0, 0.010, pan=-0.25)
for k, at in enumerate(walk_steps(-1.2, 1.15, STR(0.8), 0.0, 3.25)): fx.add(footstep(0.7), at, 0.006, pan=0.25)
fx.add(click(0.8, 0.02, 1500, 6000), 0.15, 0.004, pan=0.3)
for k, at in enumerate([0.9, 2.3]): fx.add(clunk(0.4, 30 + k, 120), at, 0.004, pan=-0.3)   # drums on the pallet knocking over the floor joints
# ---- 2. siphon (3.25 - 5.85): the pump hums, syrup glugs out through the hose ----
fx.add(pump_hum(2.65, 1.0, 1), 3.25, 0.006, pan=0.3); fx.add(gurgle(2.6, 1.0, 2, True), 3.25, 0.016, pan=-0.1)
# ---- 3. water (5.85 - 8.15): the garden hose fills the drum (its note rises as it fills) ----
fx.add(pour(2.3, 1.0, 3, 380, 820), 5.86, 0.016, pan=0.05)
# ---- 4. nar1 / 6. reserve: the warehouse's room tone (ambience below) ----
# ---- 7. load (17.4 - 19.75): truck idling at the dock, the forklift drives out and lifts to the truck bed ----
fx.add(diesel(2.5, 1.0, 4, 650, 600), 17.4, 0.012, pan=-0.3)
fx.add(motor(2.3, [(0, 300), (1.0, 420), (2.2, 300), (2.3, 260)], 1.0, 5), 17.4, 0.008, pan=0.2); fx.add(hydraulic(1.5, 1.0, 6, True), 17.5, 0.010, pan=0.2)
fx.add(clunk(0.5, 7, 110), 19.6, 0.008, pan=0.1)
# ---- 8. shack (19.75 - 22.4): a drum drains through the pump into the tank while another is refilled from the hose ----
fx.add(pump_hum(2.65, 1.0, 8), 19.75, 0.006, pan=-0.2); fx.add(gurgle(2.65, 1.0, 9, True), 19.75, 0.010, pan=-0.3); fx.add(pour(2.65, 1.0, 10, 520, 760), 19.75, 0.012, pan=0.3)
# ---- 9. return (22.4 - 24.7): the forklift rolls the pallet into the gap at tier 4, sets it down (23.98), backs out beeping ----
fx.add(motor(1.6, [(0, 320), (1.0, 360), (1.5, 260), (1.6, 0)], 1.0, 11), 22.4, 0.008, pan=0.15)
fx.add(hydraulic(0.18, 0.8, 12, False), 23.9, 0.008); fx.add(clunk(0.9, 13, 95), 23.98, 0.020, pan=-0.1); fx.add(clunk(0.5, 14, 160), 24.05, 0.008, pan=-0.1)
fx.add(motor(0.7, [(0, 260), (0.4, 330), (0.7, 280)], 1.0, 15), 24.05, 0.007, pan=0.15)
for at in (24.08, 24.48): fx.add(beep(1050, 0.22, 0.8), at, 0.004, pan=0.2)
# ---- 10. bottles (24.7 - 26.5): three little bottles ----
for k, at in enumerate([24.78, 25.0, 25.22]): fx.add(clink(0.6, 40 + k, [2900, 3300, 3700][k]), at, 0.003, pan=-0.2 + 0.2 * k)
# ---- 11. trucks (26.5 - 31.15): two trucks on the highway at night, the camera close to them ----
fx.add(diesel(4.7, 1.0, 16, 1450, 1100), 26.5, 0.03, pan=0.2); fx.add(diesel(4.7, 1.0, 17, 1380, 900), 26.5, 0.014, pan=-0.2)
fx.add(road(4.7, 1.0, 18) * env_pts([(0, 0.3), (2.3, 1), (4.7, 0.6)], int(4.7 * SR)), 26.5, 0.02)
# ---- 12. months (31.15 - 33.8): the seasons rush by ----
fx.add(whoosh(1.0, 0.8), 31.25, 0.012); fx.add(whoosh(0.8, 0.7), 32.3, 0.010)
for k, at in enumerate([32.7, 33.1, 33.45]): fx.add(lark(0.5, 1.0, 50 + k), at, 0.004, pan=0.4 - 0.3 * k)
# ---- 13. inspect (33.8 - 37.0): steps on the drum lids, then the drum tips (35.25): a hollow boom and a wobble ----
xs = lambda t: -12.4 + 2.35 * ease(rngd(t, 33.8, 35.3)); last = 0
for i in range(1, 200):
    t = 33.8 + i / 200 * 1.5; ph = int((xs(t) + 12.4) / STR(0.55))
    if ph > last: last = ph; fx.add(step_metal(0.8, 60 + ph), t, 0.010, pan=-0.1)
fx.add(drum_boom(1.0, 70, True), 35.27, 0.05, pan=0.05); fx.add(wobble(1.5, 1.0, 71), 35.4, 0.025, pan=0.05)
# ---- 14. police (37.0 - 40.35): a siren whoop, radio chatter, an empty drum knocked ----
fx.add(siren(1.1, 1.0), 37.02, 0.012, pan=0.35); fx.add(radio(1.6, 1.0, 72), 38.2, 0.006, pan=-0.4); fx.add(drum_boom(0.7, 73, True), 37.6, 0.016, pan=0.15)
# ---- 15. gone (40.35 - 45.4): the barrels vanish in a wave from the back corner (scene: delay = dist / 46 * 2.6 from 40.9) ----
for i in range(70):
    d = 4 + 60 * hsh(i, 80); at = 40.9 + d / 46 * 2.6 + 0.5 * hsh(i, 81)
    if at < 45.2: fx.add(sparkle(0.4 + 0.3 * hsh(i, 82), 100 + i), at, 0.0035, pan=(hsh(i, 83) - 0.5) * 1.2)
fx.add(rev_cymbal(0.7, 0.6), 40.25, 0.01)
# ---- 16. nar2 (45.4 - 48.1): sap dripping into the buckets ----
for k, at in enumerate(np.arange(45.6, 48.1, 0.63)): fx.add(drip(0.5, 120 + k), at, 0.003, pan=0.4 if k % 2 else -0.3)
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
def trem(notes, dur, vel=1.0, rate=11, bright=3000):
    x = strings(notes, dur, vel, 0.6, 0.6, bright, 0.003); n = len(x) if x.ndim == 1 else x.shape[-1]; t = tt(n)
    return x * (0.65 + 0.35 * np.sin(2 * np.pi * rate * t))
def stab(notes, vel=0.2, dur=0.22, bright=2200): return strings(notes, dur, vel, 0.01, 0.12, bright, 0.0)
CH = {'Am': ['A2', 'E3', 'A3', 'C4'], 'F': ['F2', 'C3', 'F3', 'A3'], 'E': ['E2', 'B2', 'E3', 'G#3'], 'Dm': ['D3', 'F3', 'A3', 'D4'], 'C': ['C3', 'G3', 'C4', 'E4'], 'G': ['G2', 'D3', 'G3', 'B3'], 'A': ['A2', 'E3', 'A3', 'C#4'], 'D': ['D3', 'F#3', 'A3', 'D4']}
WALK = ['A2', 'C3', 'E3', 'D#3', 'E3', 'G3', 'F3', 'E3']   # the sneaky pizzicato walking bass (one bar of eighths)
MOTIF = [(0, 'A4', 0.5), (0.5, 'C5', 0.5), (1, 'E5', 1), (2, 'D#5', 0.5), (2.5, 'E5', 0.5), (3, 'B4', 1), (4, 'C5', 0.5), (4.5, 'B4', 0.5), (5, 'A4', 2)]
def motif(t0, inst='celesta', vel=0.25, semis=0, beat=BEAT, pan=0.0, major=False):
    for b, nm, d in MOTIF:
        if major and nm[:-1] in ('C',): nm = 'C#' + nm[-1]
        f = hz(nm) * 2 ** (semis / 12); D = d * beat
        x = piano(f, max(1.4, D + 1.0), vel) if inst == 'piano' else horn(f, D + 0.2, vel) if inst == 'horn' else celesta(f, 1.6, vel) if inst == 'celesta' else pizz(f, vel) if inst == 'pizz' else strings([nm], D + 0.3, vel, 0.12, 0.4, 2600)
        put(x, t0 + b * beat, 1.0, pan)
def walkbar(t0, semis=0, vel=0.3, bars=1, pan=-0.15):
    for b in range(bars):
        for j, nm in enumerate(WALK): put(pizz(hz(nm) * 2 ** (semis / 12), vel, 0.4), t0 + (b * 8 + j) * BEAT / 2, 1.0, pan)
def ticks(t0, t1, every=BEAT / 2, vel=0.25, accent=4):
    j = 0; at = t0
    while at < t1: put(woodblock(vel * (1.4 if j % accent == 0 else 0.8), 1400 if j % 2 else 1100), at, 1.0, 0.3); at += every; j += 1
def brushbeat(t0, t1, vel=0.3):
    at = t0; j = 0
    while at < t1: put(brushes(vel * (1.0 if j % 2 else 0.6), 0.16), at, 1.0, 0.15); at += BEAT / 2; j += 1
# A. hook 0 - 3.25: creeping: high tremolo, the walking bass, a tick; the title boom comes from the events
put(trem(['E5', 'A5'], 3.3, 0.06, 12, 4200), 0.0, 1.0, pan=0.2); put(pad(['A1', 'E2'], 3.4, 0.18, 0.4, 0.4), 0.0, 1.0)
walkbar(0.05, 0, 0.3, 1); ticks(0.05, 3.2, BEAT, 0.18)
put(stab(CH['Am'], 0.16), 2.45, 1.0); put(stab(['E2', 'B2', 'E3', 'G#3'], 0.18), 2.85, 1.0)
# B. siphon + water 3.25 - 8.15: the groove ducks to bass and ticks; celesta plinks on the drain and the hose; a comic stab on 'water'
walkbar(3.3, 0, 0.26, 2); ticks(3.3, 8.0, BEAT, 0.15)
for at, nm in [(3.6, 'E6'), (4.2, 'D#6'), (4.8, 'D6'), (5.4, 'C#6')]: put(celesta(hz(nm), 1.4, 0.18), at, 1.0, pan=0.2)   # syrup draining: a falling line
for at, nm in [(6.1, 'A5'), (6.5, 'C6'), (6.9, 'E6')]: put(celesta(hz(nm), 1.4, 0.2), at, 1.0, pan=0.2)                     # water rising
put(stab(['A2', 'D#3', 'A3', 'C4'], 0.2, 0.3), 7.04, 1.0); put(pizz(hz('A1'), 0.5, 0.6), 7.04, 1.0)
# C. nar1 8.15 - 11.45: sparse: a held low A, a playful pizzicato flourish on 'ridiculous', a resolve on 'happened'
put(pad(['A2', 'E3'], 3.3, 0.14, 0.3, 0.6), 8.15, 1.0)
for j, nm in enumerate(['E4', 'F4', 'F#4', 'G4', 'G#4']): put(pizz(hz(nm), 0.28, 0.4), 8.9 + j * 0.11, 1.0, pan=0.2)
put(pizz(hz('A4'), 0.35, 0.6), 9.5, 1.0, pan=0.2); put(stab(['A2', 'E3', 'A3'], 0.16, 0.4), 10.42, 1.0)
# D. aerial + reserve 11.45 - 17.4: wide and warm: C major to A minor strings, the motif on celesta over Quebec
for at, chd, d in [(11.45, 'C', 3.0), (14.25, 'F', 1.6), (15.85, 'E', 1.55)]:
    put(strings(CH[chd] + [CH[chd][2][:-1] + '4'], d + 0.8, 0.17, 0.5, 0.9, 1600), at, 1.0); put(strings([CH[chd][0][:-1] + '1'], d + 0.8, 0.17, 0.5, 0.9, 450), at, 1.0)
motif(11.7, 'celesta', 0.22, 3, BEAT * 0.75, 0.15)   # in C (A minor motif up a minor third)
put(harp(hz('C4'), 1.6, 0.3), 11.5, 1.0); put(timp(hz('C2'), 0.4, 1.6), 11.45, 1.0)
walkbar(14.3, 0, 0.22, 2, -0.2)
# E. load / shack / return 17.4 - 24.7: the heist groove: walking bass, brushes, ticks, string stabs, timpani on the bar
PROG = ['Am', 'Am', 'F', 'E', 'Am', 'Am', 'F', 'E']; BAR = 4 * BEAT
for b, chd in enumerate(PROG):
    t0 = 17.4 + b * BAR
    if t0 > 24.6: break
    semi = {'Am': 0, 'F': -4, 'E': -5}[chd]; walkbar(t0, semi, 0.32, 1)
    for s in (BEAT * 1.5, BEAT * 3.5): put(stab(CH[chd], 0.13), t0 + s, 1.0, 0.1)
    put(timp(hz(CH[chd][0]), 0.35, 1.0), t0, 1.0)
brushbeat(17.4, 24.65, 0.28); ticks(17.4, 24.65, BEAT, 0.12)
motif(19.9, 'pizz', 0.3, 12, BEAT * 0.5, 0.25); motif(22.45, 'celesta', 0.16, 0, BEAT * 0.5, 0.25)
put(riser(1.5, 0.25, 300, 4000), 23.2, 1.0)
# F. bottles 24.7 - 26.5: stop-time: three plinks, a breath, then a hit on 'They' (26.48)
for k, (at, nm) in enumerate([(24.78, 'E6'), (25.0, 'G6'), (25.22, 'B6')]): put(glock(hz(nm), 1.0, 0.25), at, 1.0, pan=-0.2 + 0.2 * k)
put(pad(['E2', 'B2'], 1.7, 0.12, 0.2, 0.4), 24.7, 1.0)
put(brass(['A2', 'E3', 'A3', 'C4'], 0.6, 0.4, 0.02, 0.4, 2000), 26.48, 1.0); put(timp(hz('A1'), 0.9, 1.4), 26.48, 1.0); put(cymbal(0.4, 1.8), 26.48, 1.0)
# G. trucks 26.5 - 31.15: the groove, bigger: brass stabs, the motif on strings, cymbal swell into the time-lapse
for b, chd in enumerate(['Am', 'F', 'Dm', 'E']):
    t0 = 26.8 + b * BAR * 0.8
    semi = {'Am': 0, 'F': -4, 'Dm': 5, 'E': -5}[chd]; walkbar(t0, semi, 0.34, 1)
    for s in (0, BEAT * 1.5 * 0.8, BEAT * 2.5 * 0.8): put(brass(CH[chd], 0.25, 0.16, 0.02, 0.15, 2000), t0 + s, 1.0, 0.15)
    put(timp(hz(CH[chd][0]), 0.45, 1.0), t0, 1.0)
brushbeat(26.6, 31.0, 0.32); motif(27.6, 'strings', 0.12, 0, BEAT * 0.7, -0.1)
put(swell_cym(1.3, 0.35), 29.85, 1.0)
# H. months 31.15 - 33.8: a music-box arpeggio that speeds up through the seasons, over a pad
put(pad(['A2', 'E3', 'C4'], 2.7, 0.15, 0.3, 0.6), 31.15, 1.0)
at = 31.2; gap = 0.22; j = 0; ARP = ['A5', 'C6', 'E6', 'A6', 'E6', 'C6']
while at < 33.7: put(celesta(hz(ARP[j % 6]), 1.0, 0.16), at, 1.0, pan=0.3 * np.sin(j)); at += gap; gap = max(0.09, gap * 0.94); j += 1
# I. inspect 33.8 - 37.0: suspense: low tremolo, a tick per step, a heartbeat timp; the hollow drum lands on a hit (35.27)
put(trem(['A2', 'E3'], 1.6, 0.12, 9, 1200), 33.8, 1.0); put(trem(['A#4', 'B4'], 1.6, 0.06, 13, 3000), 33.8, 1.0, pan=0.25)
for at in (33.85, 34.45, 35.0): put(timp(hz('A1'), 0.35, 0.8), at, 1.0)
put(stab(['A#2', 'E3', 'A#3', 'D#4'], 0.26, 0.5, 2600), 35.27, 1.0); put(boom(1.6, 0.35, 60, 34), 35.27, 1.0)
for j, nm in enumerate(['E5', 'D#5', 'D5', 'C#5', 'C5']): put(pizz(hz(nm), 0.24, 0.4), 35.65 + j * 0.24, 1.0, pan=0.2)   # the drum rocking to a stop
# J. police 37.0 - 40.35: low brass and strings, determined
for at, chd, d in [(37.0, 'Dm', 1.6), (38.6, 'E', 1.75)]:
    put(brass([CH[chd][0], CH[chd][1], CH[chd][2]], d, 0.18, 0.08, 0.6, 1100), at, 1.0); put(strings(CH[chd], d + 0.4, 0.12, 0.2, 0.6, 1300), at, 1.0)
walkbar(37.05, 5, 0.22, 1); walkbar(38.65, -5, 0.22, 1); put(timp(hz('D2'), 0.5, 1.2), 37.0, 1.0); put(timp(hz('E2'), 0.5, 1.2), 38.6, 1.0)
# K. gone 40.35 - 45.4: a falling celesta cascade as the barrels vanish, a reverse cymbal; a firm chord on '3,000' (42.4)
put(pad(['A2', 'E3', 'A3'], 5.0, 0.15, 0.6, 1.0), 40.35, 1.0)
for j in range(22):
    at = 40.9 + j * 0.16; nm = ['E7', 'C7', 'A6', 'E6', 'C6', 'A5', 'E5', 'C5'][j % 8]
    put(celesta(hz(nm) * (0.5 if j >= 8 else 1) * (0.5 if j >= 16 else 1), 1.2, 0.13), at, 1.0, pan=0.4 * np.sin(j * 1.3))
put(strings(CH['F'] + ['A4'], 1.6, 0.16, 0.05, 0.8, 1700), 42.4, 1.0); put(timp(hz('F1'), 0.6, 1.5), 42.4, 1.0)
put(strings(CH['E'] + ['B4'], 2.4, 0.15, 0.4, 0.9, 1500), 44.0, 1.0); put(strings(['E1'], 2.4, 0.15, 0.4, 0.9, 400), 44.0, 1.0)
# L. nar2 45.4 - 48.1: warm piano over strings in A major
for at, chd, d in [(45.4, 'D', 1.35), (46.75, 'A', 1.35)]: put(strings(CH[chd], d + 0.6, 0.13, 0.4, 0.8, 1400), at, 1.0); put(strings([CH[chd][0][:-1] + '1'], d + 0.6, 0.13, 0.4, 0.8, 420), at, 1.0)
for b, nm in enumerate(['F#4', 'A4', 'D5', 'C#5', 'A4', 'E5']): put(piano(hz(nm), 2.0, 0.2), 45.55 + b * 0.42, 1.0, pan=-0.15)
# M. title 48.1 - 53.6: the motif in A major on horns and strings over the full band, settling on A
for at, chd, d in [(48.1, 'A', 1.5), (49.6, 'D', 1.2), (50.8, 'E', 1.0), (51.8, 'A', 1.8)]:
    put(strings(CH[chd] + [CH[chd][1][:-1] + '4'], d + 1.0, 0.19, 0.3, 1.2, 1800), at, 1.0); put(strings([CH[chd][0][:-1] + '1'], d + 1.0, 0.19, 0.3, 1.2, 480), at, 1.0)
motif(48.25, 'horn', 0.19, 0, BEAT * 0.55, 0.1, major=True); motif(48.25, 'celesta', 0.14, 12, BEAT * 0.55, -0.2, major=True)
walkbar(48.2, 0, 0.22, 1); put(timp(hz('A1'), 0.6, 2.2), 51.8, 1.0); put(swell_cym(1.4, 0.3), 50.4, 1.0)
put(pizz(hz('A2'), 0.4, 0.8), 52.5, 1.0); put(pizz(hz('A3'), 0.3, 0.8), 52.5, 1.0)
music = reverb(music, 2.2, 0.26, seed=11)

# ================= AMBIENCE (per scene, crossfaded at the cuts) =================
amb = np.zeros((2, N)); F = 0.2
def span_env(a, b, v=1.0):
    p = [(a, v)] if a <= 0 else [(a, 0), (a + F, v)]
    p += [(b, v), (b + F, 0)] if b < DUR else [(DUR, v)]
    return env_pts(p)
def bed(x_st, spans, gain): amb[:] += x_st * sum(span_env(a, b, 1.0) * v for a, b, v in spans) * gain
ROOM = np.stack([roomtone(DUR, 21), roomtone(DUR, 22)]); bed(ROOM, [(0, 3.25, 1.0), (8.15, 11.45, 0.8), (14.25, 17.4, 1.0), (22.4, 26.5, 1.0), (33.8, 37.0, 0.9), (40.35, 45.4, 0.8)], 0.010)
WIND = np.stack([wind(DUR, 31), wind(DUR, 32)]); bed(WIND, [(11.45, 14.25, 1.0), (17.4, 19.75, 0.9), (26.5, 31.15, 1.0), (31.15, 32.4, 0.6), (45.4, 48.1, 0.5), (48.1, DUR, 0.8)], 0.012)
SHK = np.stack([wind(DUR, 41, 0.3, 60, 500), wind(DUR, 42, 0.3, 60, 500)]); bed(SHK, [(3.25, 8.15, 1.0), (19.75, 22.4, 1.0)], 0.008)   # wind against the shack's boards
SUM = np.stack([crickets(DUR, 1.0, 51, 4600), crickets(DUR, 1.0, 52, 4300)]); bed(SUM, [(37.0, 40.35, 0.6)], 0.003)
bl = np.zeros(N)
for at in [32.9, 37.4, 38.9, 39.8, 46.2]: b = lark(0.6, 1.2, int(at * 10)); i = int(at * SR); bl[i:i + len(b)] += b[:max(0, min(len(b), N - i))]
amb += pan_st(bl, 0.35) * 0.003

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

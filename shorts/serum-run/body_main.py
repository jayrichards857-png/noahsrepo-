# ================= THE SERUM RUN (Alaska, 1925): score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is an original piece in E minor (84 bpm): a cold, sparse night over Nome; a sad cello for the ward;
# a pulse that starts with the train on the map; tom-tom 'paws' and tremolo strings in the blizzard; a lift of hope on
# 'sled dogs were their only hope'; a driving adventure ostinato with a horn theme for the relay, Togo and the sea ice;
# a dark push through Balto's night; dawn and a warm brass arrival on 'Nome'; a resolved chord on 'success'; a light
# 1920s celebration in Central Park; and the theme again, settling to E major at the end.
# Sound effects follow the same numbers the picture uses (team speeds, the stride of the dogs, walking speeds, the
# claps and camera flashes in New York, the sled stopping on Front Street) and the overlay's event list (events.json).
BEAT = 60 / 84
DOG_STRIDE = 1.45          # metres per gallop cycle (scene.js: phase = s / 1.45 * 2 pi)

# ---------------- SFX for this short ----------------
def tick(vel=1.0):
    n = int(0.03 * SR); t = tt(n); x = np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 260) + 0.4 * filt(nz(n), 3000, 9000) * np.exp(-t * 400)
    return vel * norm(x)
def bark(vel=1.0, f0=520, dur=0.16, seed=0):  # a husky's short yip-bark
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    f = f0 * (1 + 0.35 * np.exp(-t * 25)) * (1 - 0.3 * t / dur) * (1 + 0.02 * r.standard_normal())
    ph = np.cumsum(f) / SR; src = 2 * (ph % 1) - 1 + 0.25 * filt(r.standard_normal(n), 300, 5000)
    x = filt(src, 500, 1000, 2) + 0.7 * filt(src, 1200, 1900, 2) + 0.3 * filt(src, 2400, 3400, 2) + 0.2 * filt(r.standard_normal(n), 1000, 4500) * np.exp(-t * 50)
    return vel * norm(x) * np.minimum(1, t / 0.006) * np.exp(-t * 9) * np.sin(np.pi * np.minimum(1, t / dur)) ** 0.4
def howl(vel=1.0, dur=2.6, f0=480, seed=4):  # a husky's long howl: a voiced glide up, a hold, a fall
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n); k = t / dur
    f = f0 * (1 + 0.45 * np.sin(np.pi * np.minimum(1, k * 1.6)) - 0.25 * np.maximum(0, k - 0.7) / 0.3) * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t))
    src = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR) + 0.08 * r.standard_normal(n)
    return vel * norm(filt(src, 300, 3000)) * np.sin(np.pi * k) ** 0.7
def whimper(vel=1.0, dur=0.4):
    n = int(dur * SR); t = tt(n); k = t / dur; f = 980 + 420 * np.sin(np.pi * k * 0.8) - 200 * k
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.015 * np.sin(2 * np.pi * 11 * t))) / SR) + 0.15 * filt(nz(n), 900, 4000)
    return vel * norm(filt(x, 400, 5000)) * np.sin(np.pi * k) ** 1.2
def pant(dur, vel=1.0, rate=4.4, seed=3):  # a dog panting: quick breathy in-outs
    r = np.random.default_rng(seed); n = int(dur * SR); x = np.zeros(n)
    for k, at in enumerate(np.arange(0, dur - 0.1, 1 / rate)):
        m = int(0.1 * SR); tm = tt(m); b = filt(r.standard_normal(m), 900 if k % 2 else 1300, 5200) * np.sin(np.pi * tm / 0.1) ** 2
        i = int(at * SR); x[i:i + m] += b * (0.7 if k % 2 else 1.0)
    return vel * norm(x)
def snowstep(vel=1.0, seed=None):  # a boot in dry, very cold snow: a squeaky crunch
    r = np.random.default_rng(seed); n = int(0.16 * SR); t = tt(n)
    x = filt(r.standard_normal(n), 600, 6000) * np.exp(-t * 28) * (r.random(n) > 0.45) + 0.5 * np.sin(2 * np.pi * 70 * t) * np.exp(-t * 50)
    x += 0.25 * np.sin(2 * np.pi * r.uniform(1100, 1700) * t) * np.exp(-t * 40) * (r.random(n) > 0.3)   # the squeak of snow at -40
    return vel * norm(x) * np.minimum(1, t / 0.002)
def pawfall(vel=1.0, r=rng):  # a padded paw landing in snow
    n = int(0.07 * SR); t = tt(n)
    return vel * norm(filt(r.standard_normal(n), 250, 3200) * np.exp(-t * 70) * (r.random(n) > 0.35) + 0.45 * np.sin(2 * np.pi * 95 * t) * np.exp(-t * 85))
def team_paws(t0, t1, speed, n_dogs=7, seed=1, vel=1.0, trot=False):
    """the patter of a whole team: every dog lands 4 paws a stride (a trot: 2 pairs), stride = DOG_STRIDE metres"""
    r = np.random.default_rng(seed); out = np.zeros((2, N))
    for d in range(n_dogs):
        ph = r.uniform(0, 1); pan = r.uniform(-0.5, 0.5); g = r.uniform(0.6, 1.0) * (1.25 if d == 0 else 1.0)
        t = t0 + ph * DOG_STRIDE / max(0.3, speed(t0))
        while t < t1:
            v = speed(t); per = DOG_STRIDE / max(0.3, v)
            offs = [0.0, 0.5] if trot else [0.0, 0.12, 0.45, 0.57]
            for o in offs:
                at = t + o * per + r.normal(0, 0.006)
                if t0 <= at < t1:
                    x = pawfall(g * min(1, v / 3.5) * vel, r); i = int(at * SR); L = min(len(x), N - i)
                    if L > 0: out[:, i:i + L] += pan_st(x[:L], pan)
            t += per
    return out
def runners(t0, t1, speed, vel=1.0, seed=2):   # sled runners on hard snow: a hiss and a low scrape, louder with speed
    r = np.random.default_rng(seed); n = int((t1 - t0) * SR); t = t0 + tt(n); v = np.clip(np.array([speed(x) for x in t[::441]]) / 5, 0, 1.2)
    env = np.interp(np.arange(n), np.arange(len(v)) * 441, v)
    x = 0.7 * filt(r.standard_normal(n), 2500, 9000) + 0.5 * filt(r.standard_normal(n), 180, 900) * (0.8 + 0.2 * np.sin(2 * np.pi * 7 * t))
    return vel * norm(x) * env * seg(n, 0.15, 0.2)
def jingle(t0, t1, speed, vel=1.0, seed=3):   # harness snaps and buckles knocking with the stride
    r = np.random.default_rng(seed); out = np.zeros(N); t = t0
    while t < t1:
        v = speed(t); per = DOG_STRIDE / max(0.3, v) / 2; t += per * r.uniform(0.8, 1.2)
        m = int(0.07 * SR); tm = tt(m); f = r.uniform(2800, 5200)
        b = (np.sin(2 * np.pi * f * tm) + 0.5 * np.sin(2 * np.pi * f * 1.51 * tm)) * np.exp(-tm * 70) * min(1, v / 3)
        i = int(t * SR)
        if i + m < N and t < t1: out[i:i + m] += b * r.uniform(0.3, 1)
    return vel * out
def cough(vel=1.0, seed=5, n_bursts=2):   # a small child's dry cough
    r = np.random.default_rng(seed); n = int(0.5 * SR); x = np.zeros(n)
    for k in range(n_bursts):
        m = int(0.13 * SR); tm = tt(m); f = 330 * (1 - 0.3 * tm / 0.13)
        b = (0.8 * filt(r.standard_normal(m), 500, 3500) + 0.35 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-tm * 22) * np.minimum(1, tm / 0.004)
        i = int(k * 0.19 * SR); x[i:i + m] += b * (1 - 0.3 * k)
    return vel * norm(x)
def ice_crack(vel=1.0, seed=6):   # sea ice cracking far off: a snap, then the dispersive 'pew' of the ice singing, then a groan
    r = np.random.default_rng(seed); n = int(2.2 * SR); t = tt(n)
    snap = filt(r.standard_normal(n), 400, 6000) * np.exp(-t * 60)
    f = 200 + 2800 * np.exp(-t * 9); pew = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) * 0.5
    gr = filt(r.standard_normal(n), 40, 220) * np.exp(-t * 1.6) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * t))
    return vel * norm(snap + pew + 1.6 * norm(gr)) * np.minimum(1, t / 0.002)
def chuff(vel=1.0, dur=0.35, seed=7):   # an idling locomotive's air pump / steam exhaust
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    return vel * norm(filt(r.standard_normal(n), 300, 5000) * np.sin(np.pi * t / dur) ** 1.5 + 0.3 * filt(r.standard_normal(n), 60, 250) * np.exp(-t * 12))
def steam_whistle(vel=1.0, dur=1.4):   # a distant steam whistle: a breathy major-ish chord
    n = int(dur * SR); t = tt(n); x = sum(a * np.sin(2 * np.pi * f * t * (1 + 0.002 * np.sin(2 * np.pi * 5 * t))) for f, a in [(440, 1), (554, 0.8), (659, 0.7), (880, 0.2)])
    x += 0.5 * filt(nz(n), 400, 3000)
    return vel * norm(filt(x, 250, 4000)) * seg(n, 0.08, 0.4)
def loco_bell(vel=1.0):
    return vel * norm(bell(hz('A4'), 2.2, 1.0) + 0.3 * bell(hz('A4') * 2.01, 2.2, 1.0))
def thump(vel=1.0, f=90):   # a package set down on a sled bed
    n = int(0.25 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 30) + 0.5 * filt(nz(n), 150, 2500) * np.exp(-t * 40))
def cloth(vel=1.0, dur=0.35):   # a canvas parcel changing hands
    n = int(dur * SR); t = tt(n); return vel * norm(filt(nz(n), 1500, 7000) * np.sin(np.pi * t / dur) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t)))
def brake(dur=0.9, vel=1.0):   # the claw brake digging in: a gritty, slowing scrape
    n = int(dur * SR); t = tt(n); k = t / dur
    x = filt(nz(n), 300, 4500) * (0.5 + 0.5 * (rng.random(n) > 0.4)) * (np.sin(np.pi * np.minimum(1, k * 1.3)) ** 0.6)
    return vel * norm(x) * seg(n, 0.02, 0.15)
def claps(dur, vel=1.0, rate=40, seed=51):  # applause
    r = np.random.default_rng(seed); n = int(dur * SR); x = np.zeros(n); g = int(0.012 * SR)
    for _ in range(int(rate * dur)):
        i = r.integers(0, n - g); x[i:i + g] += r.uniform(0.3, 1) * filt(r.standard_normal(g), r.uniform(800, 1500), 7000) * np.exp(-tt(g) * 500)
    return vel * norm(x) * seg(n, 0.15, 0.4)
def clap1(vel=1.0, r=rng):
    g = int(0.014 * SR); return vel * norm(filt(r.standard_normal(g), r.uniform(800, 1500), 7000) * np.exp(-tt(g) * 450))
def flashpowder(vel=1.0):   # a press camera's magnesium flash: a 'pfoomph' and a fizz
    n = int(0.7 * SR); t = tt(n)
    x = filt(nz(n), 80, 1600) * np.exp(-t * 14) * np.minimum(1, t / 0.004) + 0.4 * filt(nz(n), 3000, 10000) * np.exp(-t * 7)
    return vel * norm(x)
def clock_tick(vel=1.0, f=2100):
    n = int(0.04 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 200) + 0.5 * filt(nz(n), 2000, 8000) * np.exp(-t * 300))
def wind(dur, seed=10, bands=((320, 0.5), (540, 0.7), (860, 0.5), (1300, 0.3)), gust=0.12, low=1.0):
    """howling Arctic wind: a broadband roar under narrow whistling bands, each swelling on its own slow random gusts"""
    r = np.random.default_rng(seed); n = int(dur * SR); t = tt(n)
    def lfo(rate):
        k = max(4, int(dur * rate)); pts = r.uniform(0, 1, k + 2); return np.interp(t, np.linspace(0, dur, k + 2), pts) ** 1.5
    x = low * filt(r.standard_normal(n), 60, 900) * (0.45 + 0.55 * lfo(gust))
    for f, a in bands: x += a * norm(filt(r.standard_normal(n), f * 0.93, f * 1.07, 2)) * lfo(gust * 1.7) * 0.6
    x += 0.25 * filt(r.standard_normal(n), 2000, 8000) * lfo(gust * 2.3)
    return norm(x)

fx = Bus()
def add_st(x, gain=1.0): fx.y[:] += x * gain
def steps(times, vel, pan=0.0, seed=0):
    r = np.random.default_rng(seed)
    for k, at in enumerate(times): fx.add(snowstep(1.0, int(r.integers(1e6))), at, vel * r.uniform(0.75, 1.0), pan=pan + r.uniform(-0.08, 0.08))
def walk_times(t0, dist, speed, stride, t_end=99):
    out, k = [], 0
    while True:
        at = t0 + (stride * (k + 0.5)) / speed
        if at > t0 + dist / speed or at > t_end: return out
        out.append(at); k += 1
STR = lambda k: 2 * 0.74 * np.sin(0.48 * k)       # the cast's step length at gait k (blocky.js)

# ---- 1. hook: Nome at night; a mother hurries her coughing child through the snow; a dog howls far off ----
steps(walk_times(0.0, 3.9, 1.0, STR(0.72)), 0.05, pan=-0.15, seed=1)
steps(walk_times(0.0, 3.9, 1.0, STR(0.8) * 0.64), 0.03, pan=-0.3, seed=2)
fx.add(cough(1.0, 5, 2), 1.55, 0.03, pan=-0.25); fx.add(cough(0.9, 6, 2), 2.55, 0.026, pan=-0.25)
fx.add(reverb(howl(1.0, 2.6, 470, 4)[None, :].repeat(2, 0), 2.0, 0.6, seed=3)[0], 0.5, 0.006, pan=0.5)
# ---- 2. the ward: the doctor lifts the old vial ----
fx.add(clock_tick(0.6, 2800), 3.62, 0.008, pan=-0.3)
# ---- 3. the map: a whistle as the train line appears ----
fx.add(steam_whistle(1.0, 1.3), 6.75, 0.006, pan=0.2)
# ---- 4. the blizzard: a team trotting at 2.3 m/s, heads down ----
sp_storm = lambda t: 2.3
add_st(team_paws(9.45, 13.2, sp_storm, 7, seed=11, trot=True), 0.03)
fx.add(runners(9.4, 13.25, sp_storm, 1.0, 12), 9.4, 0.012); fx.add(jingle(9.4, 13.2, sp_storm, 1.0, 13), 9.4, 0.01, pan=0.1)
# ---- 5. the team resting at the roadhouse: panting; the lead dog looks up ----
fx.add(pant(2.4, 1.0, 4.6, 21), 13.2, 0.012, pan=0.2); fx.add(pant(2.4, 1.0, 3.9, 22), 13.25, 0.008, pan=-0.3)
fx.add(whimper(1.0, 0.4), 14.32, 0.012, pan=0.15)
# ---- 6. Nenana: an idling locomotive; the agent lays the parcel in the sled; the team leaves ----
for at in np.arange(15.65, 19.1, 0.92): fx.add(chuff(1.0, 0.32, int(at * 10)), at, 0.012, pan=-0.45)
fx.add(loco_bell(1.0), 15.75, 0.008, pan=-0.5); fx.add(loco_bell(0.8), 16.55, 0.006, pan=-0.5)
steps(walk_times(15.6, 1.62, 1.1, STR(0.65)), 0.04, pan=-0.05, seed=3)
fx.add(cloth(1.0), 17.15, 0.03); fx.add(cloth(0.8), 17.5, 0.022); fx.add(thump(1.0, 85), 17.66, 0.05, pan=0.1)
for k, at in enumerate([18.05, 18.22, 18.36, 18.6]): fx.add(bark(1.0, 520 + 60 * (k % 3), 0.15, 30 + k), at, 0.012, pan=0.3 - 0.2 * k)
sp_dep = lambda t: max(0.0, 2.2 * (t - 18.3))
add_st(team_paws(18.35, 19.15, sp_dep, 7, seed=14), 0.03); fx.add(runners(18.3, 19.2, sp_dep, 1.0, 15), 18.3, 0.014)
fx.add(jingle(18.3, 19.1, sp_dep, 1.0, 16), 18.3, 0.012)
# ---- 8-9. Togo and the sea ice: full gallop at 4.6 m/s; the ice cracks far off ----
sp_togo = lambda t: 4.6
add_st(team_paws(23.2, 25.1, sp_togo, 7, seed=17), 0.04); fx.add(runners(23.2, 25.15, sp_togo, 1.0, 18), 23.2, 0.02); fx.add(jingle(23.2, 25.1, sp_togo, 1.0, 19), 23.2, 0.014)
add_st(team_paws(25.1, 28.4, sp_togo, 7, seed=20), 0.012); fx.add(runners(25.1, 28.45, sp_togo, 1.0, 21), 25.1, 0.006)
fx.add(ice_crack(1.0, 6), 26.15, 0.04, pan=-0.4)
# ---- 10. Balto through the night storm at 4.2 m/s ----
sp_balto = lambda t: 4.2
add_st(team_paws(28.4, 31.8, sp_balto, 7, seed=22), 0.04); fx.add(runners(28.4, 31.85, sp_balto, 1.0, 23), 28.4, 0.02); fx.add(jingle(28.4, 31.8, sp_balto, 1.0, 24), 28.4, 0.014)
# ---- 11. arrival on Front Street: 5 m/s, slowing over the last 1.4 s, the brake, then panting; people come out ----
NOME_T = 34.7
sp_arr = lambda t: 5.0 if t < NOME_T - 1.4 else max(0.0, 5.0 * (NOME_T - t) / 1.4)
add_st(team_paws(31.8, NOME_T, sp_arr, 7, seed=25), 0.04); fx.add(runners(31.8, NOME_T + 0.05, sp_arr, 1.0, 26), 31.8, 0.018); fx.add(jingle(31.8, NOME_T, sp_arr, 1.0, 27), 31.8, 0.014)
fx.add(brake(1.0, 1.0), NOME_T - 1.0, 0.02, pan=0.1)
fx.add(pant(2.6, 1.0, 4.8, 28), 34.75, 0.012, pan=0.1)
for P, (t0, d, sp, pan) in enumerate([(33.4, 2.2, 1.2, 0.35), (33.9, 2.3, 1.1, 0.05), (33.1, 2.2, 1.0, -0.4)]): steps(walk_times(t0, d, sp, STR(0.7)), 0.026, pan=pan, seed=40 + P)
# ---- 12. the handoff to Dr Welch: the lead dog panting; the nurse walks out ----
fx.add(pant(2.3, 1.0, 5.0, 31), 35.4, 0.014, pan=-0.2)
fx.add(cloth(1.0), 35.65, 0.03, pan=0.05); fx.add(cloth(1.0), 36.35, 0.03, pan=0.05)
steps(walk_times(35.6, 2.6, 0.9, STR(0.6)), 0.024, pan=0.25, seed=50)
# ---- 14. Central Park, 17 Dec 1925: three people clap; two flashes; Balto panting ----
r_cl = np.random.default_rng(60)
for P in range(3):
    for k in range(9):
        at = 40.4 + (3 * np.pi / 2 + 2 * np.pi * k) / 22 + r_cl.normal(0, 0.008)
        if at < 41.6: fx.add(clap1(1.0, r_cl), at, 0.03 * r_cl.uniform(0.7, 1), pan=[-0.4, 0.4, 0.3][P])
fx.add(claps(1.6, 1.0, 26, 62), 40.3, 0.012)   # the rest of the crowd joins in, softer
for ft in (40.62, 41.75): fx.add(flashpowder(1.0), ft, 0.05, pan=0.45); fx.add(shutter(0.7), ft - 0.02, 0.012, pan=0.45)
fx.add(pant(2.4, 1.0, 4.2, 63), 39.9, 0.006, pan=0.25)
# ---- 15. the narrator on Front Street: dogs resting, one shakes its collar ----
fx.add(pant(2.6, 1.0, 4.4, 64), 42.5, 0.007, pan=-0.45); fx.add(jingle(43.6, 43.9, lambda t: 3.0, 1.0, 65), 0, 0.01)
# ---- 16. finale: six teams running at 4.1 m/s, the camera running with them ----
sp_fin = lambda t: 4.1
add_st(team_paws(45.2, DUR, sp_fin, 10, seed=70), 0.036); fx.add(runners(45.2, DUR, sp_fin, 1.0, 71), 45.2, 0.018); fx.add(jingle(45.2, DUR, sp_fin, 1.0, 72), 45.2, 0.012)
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
CH = {'Em': ['E3', 'B3', 'E4', 'G4'], 'C': ['C3', 'G3', 'C4', 'E4'], 'G': ['G2', 'D3', 'G3', 'B3'], 'D': ['D3', 'A3', 'D4', 'F#4'],
      'Am': ['A2', 'E3', 'A3', 'C4'], 'B': ['B2', 'F#3', 'B3', 'D#4'], 'Bsus': ['B2', 'F#3', 'B3', 'E4'], 'E': ['E3', 'B3', 'E4', 'G#4'],
      'A': ['A2', 'E3', 'A3', 'C#4'], 'Em/G': ['G2', 'B3', 'E4', 'G4'], 'Cmaj7': ['C3', 'G3', 'B3', 'E4'], 'Esus': ['E3', 'B3', 'E4', 'A4']}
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
def melody(notes, t0, vel=0.32, inst='piano', pan=-0.1):   # [(beat offset, note, beats), ...]
    for b, nm, d in notes:
        f = hz(nm)
        s = piano(f, max(1.2, d * BEAT + 0.9), vel) if inst == 'piano' else horn(f, d * BEAT + 0.3, vel) if inst == 'horn' else celesta(f, 1.8, vel) if inst == 'celesta' else glock(f, 1.4, vel) if inst == 'glock' else strings([nm], d * BEAT + 0.4, vel, 0.2, 0.5, 2600)
        put(s, t0 + b * BEAT, 1.0, pan=pan)
def toms(t0, t1, per, vel0, vel1, f=(70, 88)):   # the 'paws' rhythm: long-short-short
    j = 0; at = t0
    while at < t1:
        for o, a in [(0, 1.0), (0.5, 0.55), (0.75, 0.7)]:
            x = at + o * per
            if x < t1: put(tom(vel0 + (vel1 - vel0) * (x - t0) / max(1e-3, t1 - t0), f[j % 2], 0.45) * a, x, 1.0, pan=0.2 * (-1) ** j)
        at += per; j += 1
# the theme: a rising, open horn call in E minor (the run), heard first on the ice, last at the end in E major
THEME = [(0, 'B3', 1), (1, 'E4', 1.5), (2.5, 'F#4', 0.5), (3, 'G4', 1), (4, 'A4', 1), (5, 'B4', 2), (7, 'A4', 0.5), (7.5, 'G4', 0.5), (8, 'F#4', 1), (9, 'E4', 1), (10, 'D4', 1), (11, 'E4', 3)]

# A. 0 - 3.3: a cold night: a low open-fifth drone, high celesta 'snow' notes, a shiver of high strings; a hit with the title
put(pad(['E2', 'B2'], 3.8, 0.35, 0.4, 0.8), 0.0, 0.8)
put(brass(['E2', 'B2', 'E3'], 1.6, 0.35, 0.03, 1.0, 1100), 0.35, 1.0); put(timp(hz('E2'), 0.7), 0.35, 1.0)
for b, nm in [(1.2, 'B5'), (1.75, 'G5'), (2.3, 'E6'), (2.85, 'F#5')]: put(celesta(hz(nm), 1.8, 0.12), b, 1.0, pan=0.35)
put(strings(['B4', 'C5'], 2.4, 0.05, 1.0, 0.6, 4000), 1.0, 1.0, pan=-0.3)
# B. 3.3 - 5.7: the ward: a sad cello line over Em - C
chords(['Em', 'C'], 3.3, 1.2, 0.18, 'pad', att=0.5, bass=0.4)
for at, nm, d in [(3.45, 'G3', 0.8), (4.2, 'F#3', 0.5), (4.65, 'E3', 0.6), (5.2, 'D3', 0.8)]: put(strings([nm], d + 0.3, 0.22, 0.15, 0.4, 1300, 0.006), at, 1.0, pan=-0.15)
# C. 5.7 - 9.4: the map: a pizzicato pulse (the train), rising
chords(['Em', 'C', 'Am', 'B'], 5.7, (9.4 - 5.7) / 4, 0.18, 'strings', 1300, 0.4, bass=0.45)
ostinato(['Em', 'C', 'Am', 'B'], 5.7, (9.4 - 5.7) / 4, 0.18, BEAT / 2, 'pizz')
put(riser(1.4, 0.2, 300, 4000), 8.0, 1.0)
# D. 9.4 - 13.2: the blizzard: tremolo strings, tom 'paws', a low horn
chords(['Em', 'Em', 'C', 'B'], 9.4, (13.2 - 9.4) / 4, 0.22, 'strings', 1100, 0.3, bass=0.6)
for c, at in [('Em', 9.4), ('C', 11.3)]: put(strings([up(n) for n in CH[c][1:]], 1.9, 0.05, 0.2, 0.4, 3000, 0.02), at, 1.0, pan=0.3)
toms(9.45, 13.2, BEAT * 2, 0.12, 0.25)
put(horn(hz('E3'), 1.6, 0.22), 10.1, 1.0); put(horn(hz('G3'), 1.3, 0.22), 11.6, 1.0)
# E. 13.2 - 15.6: 'sled dogs were their only hope': the music lifts to G and D
put(strings(CH['G'] + ['D5'], 1.4, 0.3, 0.3, 0.6, 1700), 13.28, 1.0); put(strings(['G1'], 1.4, 0.18, 0.3, 0.6, 400), 13.28, 1.0)
put(strings(CH['D'] + ['A4'], 1.6, 0.3, 0.3, 1.0, 1700), 14.58, 1.0); put(strings(['D2'], 1.6, 0.18, 0.3, 1.0, 400), 14.58, 1.0)
melody([(0, 'B4', 1), (1, 'D5', 1), (2, 'A4', 2)], 13.35, 0.18, 'horn', pan=0.1)
put(swell_cym(1.2, 0.18), 14.0, 1.0)
# F. 15.6 - 19.1: Nenana, 1925: a ticking expectancy, then the ostinato kicks off with the team at 18.3
chords(['Em', 'Cmaj7'], 15.6, 1.35, 0.16, 'pad', att=0.6, bass=0.5)
for j, at in enumerate(np.arange(15.65, 18.3, BEAT / 2)): put(woodblock(0.22 + 0.1 * (at - 15.6) / 2.7, 1300 if j % 2 else 1000), at, 0.5, pan=-0.3)
put(riser(1.3, 0.25, 300, 5000), 17.0, 1.0)
put(brass(['E2', 'B2', 'E3', 'G3'], 1.0, 0.35, 0.03, 0.6, 1900), 18.3, 1.0); put(timp(hz('E2'), 0.7), 18.3, 1.0)
ostinato(['Em'], 18.3, 0.8, 0.12, BEAT / 4, 'str', t_end=19.1)
# G. 19.1 - 28.4: the relay, Togo, the sea ice: the driving ostinato under the horn theme, growing
seq = ['Em', 'C', 'G', 'D', 'Em', 'C', 'Am', 'B']; L = (28.4 - 19.1) / 8
chords(seq, 19.1, L, 0.22, 'strings', 1500, 0.2, bass=0.55)
ostinato(seq, 19.1, L, 0.12, BEAT / 4, 'str', t_end=28.35, crescendo=0.6)
toms(19.15, 28.3, BEAT * 2, 0.12, 0.3)
melody(THEME, 23.25, 0.26, 'horn', pan=0.05)
put(brass(['E3', 'B3', 'E4'], 2.2, 0.2, 0.6, 0.6, 2000), 25.2, 1.0); put(swell_cym(1.6, 0.2), 24.6, 1.0)
for at in (19.1, 23.2): put(timp(hz('E2'), 0.5), at, 1.0)
# H. 28.4 - 31.8: Balto's night: darker, lower, pushing; a riser into dawn
chords(['Am', 'Em', 'C', 'Bsus'], 28.4, (31.8 - 28.4) / 4, 0.25, 'strings', 1200, 0.2, bass=0.7)
ostinato(['Am', 'Em', 'C', 'Bsus'], 28.4, (31.8 - 28.4) / 4, 0.13, BEAT / 4, 'str', t_end=31.75, crescendo=0.8)
toms(28.45, 31.7, BEAT * 2, 0.22, 0.34, (62, 78))
put(horn(hz('E3'), 1.4, 0.26), 28.6, 1.0); put(horn(hz('C4'), 1.0, 0.24), 30.1, 1.0); put(horn(hz('B3'), 1.2, 0.26), 30.6, 1.0)
put(riser(1.4, 0.3, 300, 6000), 30.4, 1.0); put(rev_cymbal(0.9, 0.3), 30.9, 1.0)
# I. 31.8 - 37.7: dawn, 'February 2nd': it opens up; a warm brass chord on 'Nome'; the handoff, quieter
chords(['C', 'G', 'D'], 31.8, 1.1, 0.24, 'strings', 1700, 0.4, bass=0.5)
ostinato(['C', 'G', 'D'], 31.8, 1.1, 0.09, BEAT / 2, 'pizz', t_end=35.1)
put(brass(['E2', 'B2', 'E3', 'G#3', 'B3'], 2.4, 0.45, 0.05, 1.4, 2000), 35.6, 1.0); put(timp(hz('E2'), 0.8), 35.6, 1.0); put(cymbal(0.25, 2.6), 35.6, 1.0)
put(strings(CH['E'] + ['B4'], 2.6, 0.24, 0.1, 1.2, 1600), 35.62, 1.0); put(strings(['E2'], 2.6, 0.18, 0.1, 1.2, 400), 35.62, 1.0)
# J. 37.7 - 39.8: 'the mission was a success': a resolved, warm chord, a piano phrase
put(strings(CH['A'] + ['E5'], 1.2, 0.2, 0.4, 0.6, 1500), 37.75, 1.0)
put(strings(CH['E'] + ['G#4'], 1.9, 0.26, 0.3, 1.2, 1600), 38.62, 1.0); put(strings(['E2'], 1.9, 0.18, 0.3, 1.2, 400), 38.62, 1.0)
put(celesta(hz('B5'), 1.8, 0.12), 38.7, 1.0, pan=0.3); put(celesta(hz('E6'), 1.8, 0.1), 39.05, 1.0, pan=0.3)
melody([(0, 'G#4', 1), (1, 'B4', 1), (2, 'E5', 2)], 37.9, 0.18, 'piano')
# K. 39.8 - 42.4: New York, 1925: a light, bouncy celebration (pizzicato and glockenspiel, a jaunty bass)
seq = ['E', 'A', 'E', 'B']; L = (42.4 - 39.8) / 4
chords(seq, 39.8, L, 0.16, 'pad', att=0.2, bass=0.0)
for k, c in enumerate(seq):
    for j in range(int(round(L / (BEAT / 2)))):
        at = 39.8 + k * L + j * BEAT / 2
        put(pizz(hz(up(ROOT[c], -1)) if j % 2 == 0 else hz(CH[c][2]), 0.24 if j % 2 == 0 else 0.15), at, 1.0, pan=0.15 * (-1) ** j)
melody([(0, 'E5', 0.5), (0.5, 'G#5', 0.5), (1, 'B5', 1), (2, 'A5', 0.5), (2.5, 'F#5', 0.5), (3, 'E5', 1)], 39.95, 0.12, 'glock', pan=0.3)
# L. 42.4 - 48.6: the narrator, then the teams: the theme once more, building, then settling on E major
seq = ['C', 'G', 'D', 'Em']; L = (45.2 - 42.4) / 4
chords(seq, 42.4, L, 0.2, 'strings', 1300, 0.5, bass=0.5)
melody([(0, 'E4', 1), (1, 'G4', 1), (2, 'A4', 1), (3, 'B4', 1.5)], 42.55, 0.18, 'piano')
put(brass(['E2', 'B2', 'E3', 'G3'], 1.2, 0.32, 0.04, 0.6, 1900), 45.2, 1.0); put(timp(hz('E2'), 0.7), 45.2, 1.0)
seq = ['Em', 'C', 'D', 'Esus', 'E']; Ls = [0.75, 0.75, 0.6, 0.6]
at = 45.2
for c, Lc in zip(seq[:-1], Ls): put(strings(CH[c], Lc + 0.5, 0.26, 0.2, 0.5, 1600), at); put(strings([up(ROOT[c], -1)], Lc + 0.5, 0.18, 0.2, 0.5, 500), at); at += Lc
ostinato(['Em', 'C', 'D', 'Esus'], 45.2, 0.675, 0.11, BEAT / 4, 'str', t_end=47.9)
toms(45.25, 47.9, BEAT * 2, 0.2, 0.26)
melody([(0, 'B4', 1), (1, 'E5', 1.5), (2.5, 'F#5', 0.5), (3, 'G#5', 3)], 45.3, 0.24, 'horn', pan=0.05)
put(strings(CH['E'] + ['B4', 'E5'], 2.0, 0.3, 0.3, 1.5, 1500), 47.9, 1.0); put(strings(['E2'], 2.0, 0.2, 0.3, 1.5, 400), 47.9, 1.0)
put(brass(['E3', 'B3', 'G#4'], 1.6, 0.2, 0.2, 1.2, 1600), 47.9, 1.0); put(cymbal(0.18, 2.0), 47.9, 1.0)
music = reverb(music, 2.6, 0.3, seed=11)

# ================= AMBIENCE (per scene, crossfaded at the cuts) =================
amb = np.zeros((2, N)); t_all = tt(N); F = 0.25
def span_env(a, b, v=1.0):
    p = [(a, v)] if a <= 0 else [(a, 0), (a + F, v)]
    p += [(b, v), (b + F, 0)] if b < DUR else [(DUR, v)]
    return env_pts(p)
def bed(x_st, spans, gain): amb[:] += x_st * sum(span_env(a, b, 1.0) * v for a, b, v in spans) * gain
W = np.stack([wind(DUR, 101), wind(DUR, 102)])                                         # the wind outside
WB = np.stack([wind(DUR, 103, gust=0.35, low=1.4), wind(DUR, 104, gust=0.35, low=1.4)])  # the blizzard: stronger, gustier
WM = np.stack([norm(filt(W[0], 40, 500)), norm(filt(W[1], 40, 500))])                  # the wind heard through a wall
bed(W, [(0, 3.3, 0.9), (13.2, 15.6, 0.7), (15.6, 19.1, 0.45), (23.2, 25.1, 0.9), (25.1, 28.4, 1.1), (31.8, 35.4, 0.55), (35.4, 37.7, 0.5), (42.4, 45.2, 0.4), (45.2, DUR, 0.7)], 0.02)
bed(WB, [(9.4, 13.2, 1.0), (28.4, 31.8, 0.95)], 0.032)
bed(WM, [(3.3, 5.7, 1.0), (5.7, 9.4, 0.6), (19.1, 23.2, 0.5), (37.7, 39.8, 0.6)], 0.016)
room = np.stack([norm(filt(nz(N), 80, 600)), norm(filt(nz(N), 80, 600))]); stove = np.stack([crackle(DUR, 1.0, 20, 12), crackle(DUR, 1.0, 20, 13)])
bed(room, [(3.3, 5.7, 1.0), (37.7, 39.8, 1.0)], 0.006); bed(stove, [(3.3, 5.7, 1.0), (37.7, 39.8, 0.8)], 0.008)
clock = np.zeros(N)
for spans in [(3.3, 5.7), (37.7, 39.8)]:
    for at in np.arange(spans[0] + 0.1, spans[1], 0.5): b = clock_tick(0.6 if int(at * 2) % 2 else 0.45); i = int(at * SR); clock[i:i + len(b)] += b
amb += pan_st(clock, -0.45) * 0.005
loco = np.stack([norm(filt(nz(N), 30, 160)), norm(filt(nz(N), 30, 160))]) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.9 * t_all))
bed(loco, [(15.6, 19.1, 1.0)], 0.02)
hiss2 = np.stack([norm(filt(nz(N), 2000, 7000)), norm(filt(nz(N), 2000, 7000))])
bed(hiss2, [(15.6, 19.1, 1.0)], 0.003)
crowd = np.stack([murmur(DUR, 1.0, 3, 8), murmur(DUR, 1.0, 4, 8)])
bed(crowd, [(39.8, 42.4, 1.0)], 0.01)
city = np.stack([norm(filt(nz(N), 40, 300)), norm(filt(nz(N), 40, 300))]) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.13 * t_all))
bed(city, [(39.8, 42.4, 1.0)], 0.012)
birds = np.zeros(N)
for at in [40.0, 41.1, 42.0]: b = lark(0.6, 0.5, int(at * 10)); i = int(at * SR); birds[i:i + len(b)] += b * 0.2      # sparrows in the park
amb += pan_st(birds, 0.35) * 0.005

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

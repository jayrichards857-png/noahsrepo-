# writes body_main.py for this Short: shared synth helpers (parts.py) + this story's own effects, music and room tones
P1, P2, P3 = eval(open('nm/parts.py').read())
HEAD = '''# ================= NAPOLEON'S RABBIT HUNT: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, in D, the key of the old hunting horn. It has two tunes: a proud hunting call for Napoleon, built only from notes a
# valveless horn can play, and a small hopping figure on plucked strings for the rabbits. The call starts out grand and keeps getting
# interrupted; the hopping figure keeps getting bigger. In the last chase the rabbits have the full orchestra and the horn is running away.
'''
SFX = open('nm/sfxlib.txt').read() + open('nm/train.txt').read() + r'''
VOW = {'a': ((730, 1180, 2650), (1, .75, .28)), 'e': ((560, 1750, 2600), (1, .7, .3)), 'o': ((520, 900, 2500), (1, .6, .15)), 'i': ((380, 2150, 2900), (1, .7, .35))}
def yell(d=.9, f0=300, vow='a', rough=.3, shape=((0, .82), (.18, 1.12), (.6, 1.06), (1, .72)), seed=1, vel=1.0):   # one man shouting: a buzzing glottis through an open mouth, pitch flung up and falling off
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); c = np.interp(t / d, [a for a, b in shape], [b for a, b in shape]); jit = filt(r.standard_normal(n), None, 28); jit = jit / (np.abs(jit).max() + 1e-9)
    fr = f0 * c * (1 + .025 * np.sin(2 * np.pi * 6.3 * t + seed) * np.clip(t / .2, 0, 1) + .035 * jit); ph = np.cumsum(fr) / SR; s = 2 * (ph % 1) - 1; s = s - .5 * np.sign(s) * (np.abs(s) > .6)
    s = s * (1 + rough * np.sin(np.pi * ph * 2 * .5) ) + (.12 + .25 * rough) * r.standard_normal(n); F, A = VOW[vow]; x = sum(a * filt(s, f * .84, f * 1.19, 2) / (np.sqrt((filt(s, f * .84, f * 1.19, 2) ** 2).mean()) + 1e-9) for f, a in zip(F, A)) + .10 * filt(s, 120, 420)
    e = np.clip(t / .035, 0, 1) * np.clip((d - t) / (.28 * d), 0, 1) ** .8; return vel * norm(x * e)
# real people shouting: parts of public-domain and CC0 recordings (README says whose), cut, and re-pitched a little so that one voice can stand for several men
REC = {k: load(f'voices/{k}.wav') for k in ('shout', 'grunts', 'hups')}
def man(k, a, b, rate=1.0, far=.3, rel=.14):   # recording, from, to, pitch (or from-pitch and to-pitch), distance
    x = REC[k][int(a * SR):int(b * SR)]; r0, r1 = rate if isinstance(rate, tuple) else (rate, rate); n = int(len(x) / ((r0 + r1) / 2)); p = np.cumsum(np.linspace(r0, r1, n)); x = np.interp(p[p < len(x) - 1], np.arange(len(x)), x)
    x = filt(x, 130, 7600 - 4600 * far); w = int(.05 * SR); x = x / (np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'same').max()) + 1e-9); x = np.clip(x, -3.2, 3.2); y = np.zeros(len(x) + int(.2 * SR)); y[:len(x)] += x * seg(len(x), .012, min(rel, len(x) / SR * .5))
    for d, g in ((.047, .20), (.089, .13), (.151, .08)): i = int(d * SR); y[i:i + len(x)] += g * far * filt(x * seg(len(x), .012, rel), 130, 2400)   # off the trees and the wall
    return y
def whipcrack(vel=1.0, seed=2):   # the lash coming round, then the crack
    r = np.random.default_rng(seed); n = int(.55 * SR); t = tt(n); a = .17; x = .16 * filt(r.standard_normal(n), 900, 4200) * np.exp(-((t - .10) / .05) ** 2) + np.where(t >= a, np.exp(-np.maximum(0, t - a) * 130), 0) * filt(r.standard_normal(n), 1100, 11000) * 1.6 + np.where(t >= a + .055, .22 * np.exp(-np.maximum(0, t - a - .055) * 24), 0) * filt(r.standard_normal(n), 500, 3200); return vel * norm(x)
def hop(vel=1.0, seed=1):   # soft feet on turf, and the grass brushed by them
    r = np.random.default_rng(seed); n = int(.13 * SR); t = tt(n); f = r.uniform(85, 150); two = lambda g: np.where(t >= g, np.exp(-np.maximum(0, t - g) * 62), 0); e = two(0) + .7 * two(r.uniform(.022, .045))
    return vel * norm(np.sin(2 * np.pi * f * t) * e + .55 * filt(r.standard_normal(n), 220, 1500) * e + .30 * filt(r.standard_normal(n), 2200, 7500) * np.sin(np.pi * np.clip(t / .11, 0, 1)) ** 2) * np.minimum(1, t / .002)
HOPS = [hop(1.0, 400 + k) for k in range(24)]
def herd(t0, t1, r0, r1, vol, seed=1, wide=.8, grass=.35, at=0.0):   # many rabbits at once: r0 to r1 landings a second, spread across the picture, with the grass moving under them
    r = np.random.default_rng(seed); n = int((t1 - t0 + .3) * SR); y = np.zeros((2, n)); u = 0.0
    while u < t1 - t0:
        k = u / (t1 - t0); u += r.exponential(1 / (r0 + (r1 - r0) * k)); i = int(u * SR); h = HOPS[r.integers(24)]; m = min(len(h), n - i)
        if m <= 0: break
        p = np.clip(at + wide * r.uniform(-1, 1), -1, 1); g = r.uniform(.3, 1) ** 1.5; y[0, i:i + m] += g * np.sqrt((1 - p) / 2) * h[:m]; y[1, i:i + m] += g * np.sqrt((1 + p) / 2) * h[:m]
    t = tt(n); e = np.clip(t / .08, 0, 1) * np.clip((t1 - t0 + .25 - t) / .25, 0, 1); gr = filt(r.standard_normal(n), 1900, 6800) * (.35 + .65 * np.abs(filt(r.standard_normal(n), 3, 16)) / .03).clip(0, 2.2); gr = gr / (np.abs(gr).max() + 1e-9)
    lv = np.sqrt((y ** 2).mean()) + 1e-9; y = y / (lv * 5.5); y += grass * gr * .6; y *= e * (.75 + .25 * np.interp(t, [0, t1 - t0], [r0 / max(r0, r1), r1 / max(r0, r1)]))
    i = int(t0 * SR); m = min(n, fx.y.shape[1] - i); j = max(0, -i); fx.y[:, i + j:i + m] += .74 * vol * y[:, j:m]
def run(t0, t1, men, vol, seed=1, rate=4.4, pan=0.0, hard=0):   # running boots: every man has his own stride
    for k in range(men):
        rt = rate * (1 + .05 * (hsh(k, seed) - .5)); a = t0 + hsh(k, seed + 3) / rt; j = 0
        while a + j / rt < t1: fx.add(low(boot(1.0, seed * 7 + 13 * k + j % 6), 3200 if hard else 1500), a + j / rt, vol * (.75 + .5 * hsh(j + 31 * k, seed)) / men ** .45, np.clip(pan + .55 * (hsh(k, seed + 5) - .5) * 2, -1, 1)); j += 1
def team4(t0, t1, vol, seed=1, pan=0.0, rate=2.5):   # horses at a gallop: three quick beats and a gap, twice over, slightly apart
    for h, off in ((0, 0), (1, .11), (2, .23), (3, .31)):
        a = t0 + off / rate; j = 0
        while a + j / rate < t1:
            for q, g in ((0, .8), (.20, 1), (.40, .9)): fx.add(HF[(h * 3 + j) % 8], a + (j + q) / rate + .008 * hsh(j, h + seed), vol * g * (.8 + .3 * hsh(j + h, seed)), pan + .25 * (h - 1.5) / 1.5)
            j += 1
HF = [hoof(1.0, 90 + k, 150 + 14 * k) for k in range(8)]
def nicker(vel=1.0, seed=4): r = np.random.default_rng(seed); d = .75; n = int(d * SR); t = tt(n); f = 520 * np.interp(t / d, [0, .2, 1], [.8, 1.15, .6]) * (1 + .09 * np.sin(2 * np.pi * 13 * t)); s = 2 * ((np.cumsum(f) / SR) % 1) - 1; return vel * norm(filt(s, 500, 2600, 2) * (.6 + .4 * np.sin(2 * np.pi * 13 * t)) + .2 * filt(r.standard_normal(n), 900, 4000)) * np.sin(np.pi * t / d) ** .5
def latch(vel=1.0, seed=3): a = tkk(1.0, 1100, seed); b = creak(.16, 1.0, 420, seed); n = int(.34 * SR); x = np.zeros(n); x[:min(n, len(a))] += .8 * a[:n]; i = int(.03 * SR); x[i:i + len(b)] += .5 * b[:n - i]; c = low(thud(1.0, seed, 150), 1400); j = int(.15 * SR); m = min(len(c), n - j); x[j:j + m] += .9 * c[:m]; return vel * norm(x)   # a wooden cage front let down on the grass
def munch(t0, t1, rate, vol, seed=1, pan=0.0):   # small teeth on a carrot
    r = np.random.default_rng(seed)
    for j in range(int((t1 - t0) * rate)): n = int(.05 * SR); t = tt(n); fx.add(norm(filt(r.standard_normal(n), 1400, 5200)) * np.exp(-t * 90), t0 + j / rate + .02 * r.random(), vol * r.uniform(.5, 1), pan)
def squeak(vel=1.0, seed=1, f=2100): n = int(.09 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(f * (1 + .25 * np.sin(np.pi * t / .09))) / SR)) * np.sin(np.pi * t / .09)
def cannon(vel=1.0, seed=5): r = np.random.default_rng(seed); n = int(1.5 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(38 * (1 + 1.6 * np.exp(-t * 16))) / SR) * np.exp(-t * 3.4) + .5 * filt(r.standard_normal(n), 40, 420) * np.exp(-t * 4.2))
BUNNY = .85   # the first version's voices, kept under the real shouts: they stand for the rabbits
Y = lambda a, d, f, v, pan=0.0, vow='a', rough=.3, seed=1, shape=((0, .82), (.18, 1.12), (.6, 1.06), (1, .72)): fx.add(low(yell(d, f, vow, rough, shape, seed), 4200), a, BUNNY * 1.12 * v, pan)
HEY = ((0, .9), (.3, 1.15), (1, .62)); UPS = ((0, .7), (.5, 1.25), (1, 1.05)); DN = ((0, 1.25), (.25, 1.2), (1, .55))
tw = lambda t0, t1, vol, seed, pan: [fx.add(lark(1.0, .5 + .5 * hsh(j, seed), seed + j), t0 + (t1 - t0) * (j + .6 * hsh(j, seed + 1)) / 3, vol * (.7 + .5 * hsh(j, seed + 2)), pan * (-1) ** j) for j in range(3)]
wsh = lambda t, d, v, pan=0.0, pk=.5: fx.add(shaped(whoosh(d, 1.0), [(0, .08), (d * pk, 1), (d, 0)]), t, v, pan)
cloth = lambda ts, v, seed=60: [fx.add(silk(.2, 1.0, seed + j), a, v, .2 * (-1) ** j) for j, a in enumerate(ts)]
# every shout: when, recording, from, to, pitch, distance, loudness, side. The clearest ones sit in the gaps between the narrator's words
SHOUT = [
  # the opening: Napoleon, the man at his side, Roustam, one behind
  (-.06, 'shout', .17, 1.42, (.90, .84), .10, .046, .0), (.34, 'grunts', 24.72, 25.50, (.96, .92), .35, .026, -.55), (.74, 'grunts', 25.90, 26.40, (.88, .84), .40, .026, .55), (1.06, 'shout', 1.20, 2.20, (.74, .70), .55, .018, .3),
  # the chase
  (5.12, 'shout', .17, 1.15, (.90, .86), .10, .036, .0), (5.62, 'grunts', 21.34, 21.90, .92, .35, .026, .5), (6.14, 'shout', .30, 1.30, (.76, .72), .45, .018, -.5), (6.94, 'grunts', 25.90, 26.40, (.94, .88), .2, .036, .25), (7.34, 'grunts', 3.98, 4.36, .94, .35, .024, -.4),
  # rabbits at their legs, then shooing them off
  (37.20, 'grunts', 17.74, 18.18, .86, .35, .022, -.35), (37.92, 'grunts', 21.34, 21.90, .84, .4, .022, .4),
  (40.40, 'hups', 2.14, 2.56, 1.06, .2, .032, .35), (40.92, 'hups', 1.20, 1.54, .92, .3, .026, -.15), (41.26, 'hups', 6.92, 7.36, 1.08, .3, .028, .4), (41.74, 'hups', 8.06, 8.42, .96, .3, .026, -.3), (42.06, 'hups', .30, .52, 1.04, .2, .030, .35),
  # they turn and run
  (44.56, 'grunts', 24.72, 25.50, (.90, .86), .3, .032, -.5), (44.94, 'shout', .17, 1.60, (.92, .84), .05, .046, .0), (45.56, 'shout', .25, 1.30, (.72, .69), .45, .018, .5), (46.06, 'grunts', 25.90, 26.40, (.86, .82), .3, .028, -.3),
  # into the carriages
  (46.80, 'grunts', 15.90, 16.92, (1.02, .96), .35, .024, .45), (47.50, 'grunts', 21.34, 21.90, .88, .3, .022, -.4), (48.00, 'shout', .17, 1.05, (.80, .74), .25, .038, .25),
  # the last dash
  (60.28, 'grunts', 24.72, 25.50, (.88, .84), .4, .026, .3), (61.00, 'shout', .25, 1.30, (.74, .70), .5, .016, -.25), (61.62, 'shout', .17, 1.10, (.86, .80), .30, .032, .2), (62.46, 'grunts', 25.90, 26.40, (.84, .80), .45, .024, .4)]
for a, k, p, q, rt, far, v, pan in SHOUT: fx.add(man(k, p, q, rt, far), a, .6 * v, pan)
# 1. hook: already running, already yelling
herd(0.0, 1.0, 62, 70, .060, 1); run(0.0, .95, 4, .050, 3, 4.5)
Y(-.05, .78, 330, .060, .0, 'a', .35, 11); Y(.10, .62, 420, .034, -.5, 'a', .2, 12, UPS); Y(.30, .66, 250, .030, .5, 'o', .5, 13); Y(.68, .62, 370, .046, .05, 'a', .3, 14, UPS)
cloth((.05, .32, .6), .016); wsh(.26, .5, .030, .4); wsh(.72, .55, .036, -.3, .4)
fx.add(shaped(whoosh(1.0, 1.0), [(0, .1), (.35, 1), (1.0, .1)]), .84, .040, 0); herd(1.0, 1.55, 15, 9, .050, 5, .6, .5); [fx.add(low(thud(1.0, 9 + j, 60), 260), a, .050, 0) for j, a in enumerate((1.02, 1.32))]; Y(1.0, .6, 190, .026, 0, 'o', .5, 15, DN)
# 2. the plan; 3. the aim that stops
tw(1.7, 3.3, .007, 3, .5); cloth((1.72, 2.3), .016, 70); fx.add(jingle(1.0, 4), 1.9, .008, .3); fx.add(nicker(1.0), 2.5, .007, -.6)
cloth((3.44, 3.66), .020, 74); fx.add(tkk(1.0, 1500, 4), 3.72, .030, .1); fx.add(tkk(1.0, 2300, 5), 3.80, .024, .1)
[fx.add(silk(.09, 1.0, 80 + j), 3.95 + .075 * j, .016, -.5 + .14 * j) for j in range(8)]; herd(3.9, 4.6, 5, 9, .020, 8, .7, .6); cloth((4.36, 4.62), .018, 90); fx.add(tkk(1.0, 1200, 6), 4.62, .018, .1); fx.add(gasp(7), 4.5, .018, 0)
# 4. the chase
herd(5.14, 7.72, 48, 78, .064, 11); run(5.14, 7.7, 5, .050, 12, 4.4); cloth((5.3, 5.8, 6.3, 6.8, 7.3), .014, 95)
Y(5.16, .70, 340, .044, 0, 'a', .35, 21); Y(5.62, .75, 260, .030, -.55, 'o', .45, 22); Y(6.14, .8, 410, .032, .5, 'a', .2, 23, UPS); Y(6.62, .72, 360, .034, .05, 'a', .4, 24, DN); Y(7.20, .62, 300, .046, -.3, 'e', .35, 25); Y(7.36, .50, 430, .030, .4, 'a', .2, 26, UPS)
wsh(5.5, .5, .022, -.4); wsh(6.5, .5, .022, .5)
# 5. the narrator in the park
tw(7.8, 10.0, .008, 15, .5); herd(7.9, 10.0, 3, 3, .010, 16, .8, .3); cloth((7.95, 8.9), .016, 100); fx.add(jingle(1.0, 6), 8.6, .005, .6)
# 6-7. Berthier's study
fx.add(fade(low(room(4.7, 8)[:int(4.7 * SR)], 500), .1, .2), 10.05, .010, 0); [fx.add(tkk(1.0, (1500, 1200)[j % 2], 30), 10.3 + .5 * j, .009, .6) for j in range(9)]
cloth((10.2, 11.2, 12.3), .016, 104); [fx.add(low(boot(1.0, 40 + j), 1400), a, .022, -.1) for j, a in enumerate((10.14, 10.62))]; fx.add(paper(1.0, .2), 11.0, .014, .1); [fx.add(low(tkk(1.0, 900 + 60 * j, 50 + j), 2600), a, .046, p) for j, (a, p) in enumerate(((12.76, -.3), (12.90, 0), (13.05, .3), (13.46, .1), (13.68, .25)))]
cloth((13.2, 13.75), .016, 108); fx.add(slip(.42, 1.0, 9), 13.72, .046, .1) if 'slip' in globals() else fx.add(paper(1.0, .36), 13.72, .046, .1); fx.add(tap(1.0), 14.16, .030, .1)
# 8. the farmyard
herd(14.8, 17.5, 8, 12, .034, 21, .8, .3); fx.add(fade(low(walla(2.6, 41), 1700), .1, .2), 14.86, .012, .2); walkn(14.72, 17.4, 44, .030, .46); fx.add(fade(low(wheels(2.4, 1.0, 9), 700), .2, .3), 14.9, .010, -.6); [fx.add(creak(.2, 1.0, 260 + 40 * j, 12 + j), a, .014, p) for j, (a, p) in enumerate(((15.0, .5), (15.9, .5), (16.7, .4)))]; tw(14.9, 17.3, .006, 25, .6); [fx.add(squeak(1.0, 1, 1900 + 200 * j), a, .005, p) for j, (a, p) in enumerate(((15.4, -.4), (16.3, .3), (17.0, -.2)))]
# 9. everything ready
fx.add(fade(low(walla(1.7, 51), 1500), .1, .2), 17.52, .011, -.3); tw(17.6, 19.2, .006, 31, .5); fx.add(jingle(1.0, 9), 17.9, .008, .4); fx.add(nicker(1.0, 8), 18.55, .008, .6); herd(17.5, 19.3, 6, 6, .016, 24, .7, .2); cloth((17.7, 18.5), .016, 112); [fx.add(creak(.14, 1.0, 380, 20 + j), a, .010, .4) for j, a in enumerate((18.0, 18.9))]
# 10. one mistake: a hand-fed rabbit
munch(19.36, 21.55, 5.2, .032, 3, .25); herd(19.3, 21.6, 5, 5, .014, 26, .7, .2); tw(19.5, 21.5, .005, 33, -.5); cloth((19.5, 20.4), .016, 116)
# 11. tame; 12. wild
herd(21.62, 23.46, 8, 9, .026, 27, .7, .5); munch(21.9, 23.4, 7, .016, 5, -.1); [fx.add(silk(.16, 1.0, 120 + j), 21.72 + .28 * j, .018, .3 * (-1) ** j) for j in range(6)]; fx.add(fade(low(walla(1.7, 55), 1200), .1, .2), 21.66, .005, .5)
fx.add(fade(wind(1.3, 1.0, 9, 420), .1, .1), 23.5, .010, 0); tw(23.5, 24.1, .006, 37, .5); wsh(23.98, .55, .046, .3, .3); herd(24.02, 24.75, 12, 7, .060, 29, .5, .7, .3); fx.add(low(thud(1.0, 5, 90), 500), 24.02, .040, 0)
# 13. the cages come open; 14. nobody leaves
[fx.add(latch(1.0, 60 + j), 24.90 + d, .060 * (.6 + .4 * hsh(j, 4)), np.clip(-.7 + 1.4 * hsh(j, 9), -1, 1)) for j, d in enumerate((0, .28, .1, .42, .02, .36, .2, .5, .6, .55, .7, .62, .75))]; herd(25.3, 26.1, 8, 16, .030, 31, .8, .4)
herd(26.1, 27.0, 10, 2, .030, 33, .8, .4); [fx.add(silk(.08, 1.0, 130 + j), 26.92 + .05 * j, .013, -.6 + .13 * j) for j in range(10)]; fx.add(fade(wind(1.6, 1.0, 11, 400), .2, .2), 26.3, .009, 0); munch(27.44, 27.8, 5, .010, 8, .2)
# 15-16. the rush
herd(27.92, 29.72, 30, 90, .074, 35); [wsh(a - .12, .42, .034, p) for a, p in ((28.5, -.3), (28.95, .3), (29.4, 0))]; [fx.add(low(thud(1.0, 7 + j, 80), 420), a + .28, .034, 0) for j, a in enumerate((28.5, 28.95, 29.4))]; herd(29.72, 31.88, 80, 86, .066, 36); fx.add(fade(low(wind(2.1, 1.0, 4, 300), 300), .1, .2), 29.72, .020, 0)
# 17. confusion
herd(31.88, 34.2, 42, 26, .036, 37, .9); fx.add(fade(low(walla(2.1, 61), 1700), .15, .2), 31.95, .018, 0); cloth((32.1, 32.7, 33.3), .016, 140); [fx.add(low(boot(1.0, 50 + j), 1200), a, .022, p) for j, (a, p) in enumerate(((32.2, -.3), (32.9, .3), (33.5, 0)))]; fx.add(yell(.34, 180, 'o', .1, UPS, 31), 33.34, .016, -.4); fx.add(yell(.30, 210, 'e', .1, UPS, 32), 33.86, .018, .4)
# 18. surrounded
herd(34.2, 37.14, 56, 70, .050, 39, 1.0); fx.add(fade(low(crowd(2.8, 1.0, 9), 1500), .2, .2), 34.26, .010, 0); cloth((34.5, 35.3, 36.1, 36.8), .014, 146)
# 19. legs; 20. refusing
herd(37.14, 38.36, 24, 24, .044, 41, .6, .5); [(wsh(a - .1, .32, .026, p), fx.add(low(soft(1.0, 70 + j), 1100), a + .16, .046, p)) for j, (a, p) in enumerate(((37.34, -.3), (37.66, .3), (37.98, -.1)))]; Y(37.14, .5, 300, .024, -.2, 'e', .3, 41, UPS); Y(37.9, .44, 330, .026, .2, 'a', .3, 42, HEY); cloth((37.2, 37.6, 38.0), .018, 150)
herd(38.36, 40.34, 22, 20, .036, 43, .7, .5); [fx.add(low(soft(1.0, 80 + j), 900), 38.55 + .3 * j, .030, .25 * (-1) ** j) for j in range(6)]; cloth((38.5, 39.0, 39.6), .016, 154); fx.add(squeak(1.0, 3, 1700), 39.15, .006, .3)
# 21. shooing them off; whips land on the lash, and are ignored
herd(40.34, 42.34, 30, 34, .038, 45, .9); [fx.add(whipcrack(1.0, 3 + j), a - .17, .088, p) for j, (a, p) in enumerate(((41.16, .35), (41.96, .35)))]; Y(40.40, .36, 260, .036, .35, 'e', .4, 51, HEY); Y(40.84, .34, 300, .026, -.1, 'e', .3, 52, HEY); Y(41.24, .44, 240, .030, .4, 'a', .5, 53, HEY); Y(41.62, .34, 320, .026, -.3, 'e', .3, 54, HEY); Y(42.02, .34, 270, .034, .35, 'e', .4, 55, HEY); [wsh(a, .3, .016, p) for a, p in ((40.6, -.5), (41.5, -.4))]; [fx.add(low(claps(.3, 1.0, 5 + j, 12), 2400), a, .014, -.3) for j, a in enumerate((40.7, 41.4))]
# 22. they keep coming
herd(42.34, 44.4, 60, 92, .064, 47, 1.0); [wsh(a, .4, .022, p) for a, p in ((42.8, .4), (43.5, -.4))]; fx.add(fade(low(crowd(1.9, 1.0, 12), 1400), .2, .1), 42.4, .008, 0)
# 23. the retreat; 24. the carriage
fx.add(gasp(9), 44.42, .030, 0); cloth((44.62, 44.8, 45.3, 45.8, 46.3), .018, 160); herd(44.4, 46.7, 50, 84, .060, 49, .9); run(45.0, 46.7, 5, .056, 21, 4.4)
Y(44.90, .74, 400, .036, -.45, 'a', .25, 61, UPS); Y(45.02, .80, 330, .048, 0, 'a', .4, 62); Y(45.44, .74, 255, .034, .4, 'o', .5, 63); Y(45.86, .8, 290, .030, .55, 'a', .4, 64); Y(46.1, .62, 380, .034, -.05, 'a', .3, 65, UPS)
herd(46.7, 48.84, 74, 46, .050, 51, .9); run(46.7, 47.55, 3, .052, 23, 4.4); Y(46.66, .74, 350, .040, 0, 'a', .35, 66); Y(46.98, .70, 420, .030, -.5, 'a', .2, 67, UPS); [fx.add(low(boot(1.0, 90 + j), 900), a, .060, 0) for j, a in enumerate((47.72, 48.04, 48.34))]; fx.add(creak(.3, 1.0, 210, 31), 47.72, .020, .1); fx.add(low(rattle(.4, 1.0, 7), 2200), 48.02, .016, .2); fx.add(nicker(1.0, 12), 48.0, .012, .6); Y(48.02, .58, 280, .026, .5, 'a', .4, 68)
# 25. think about that
fx.add(low(slam(1.0), 900), 48.80, .030, .3); tw(48.9, 50.0, .005, 51, .5); herd(48.84, 50.0, 7, 4, .012, 53, .8, .3); cloth((49.0, 49.6), .016, 170); Y(48.86, .6, 330, .010, -.7, 'a', .3, 69)
# 26. the empire map: a flag for every thump
fx.add(fade(low(room(2.4, 9)[:int(2.4 * SR)], 400), .1, .1), 50.02, .008, 0); [(fx.add(tkk(1.0, 1000 + 70 * j, 60 + j), a + .16, .040, -.4 + .13 * j), fx.add(low(thud(1.0, 30 + j, 100), 700), a + .16, .036, -.4 + .13 * j)) for j, a in enumerate((50.25, 50.75, 50.95, 51.1, 51.3, 51.6, 51.85))]; cloth((50.3, 51.2), .016, 174)
# 27. forced to retreat; 28. hungry
herd(52.45, 54.66, 50, 60, .044, 55, .9); run(52.45, 54.6, 3, .044, 27, 4.2); cloth((52.6, 53.2, 53.8), .014, 178); fx.add(fade(low(crowd(2.0, 1.0, 21), 1500), .15, .2), 52.5, .009, 0)
herd(54.66, 56.5, 34, 40, .042, 57, .8, .5); munch(54.9, 56.3, 9, .016, 11, .1); [fx.add(low(soft(1.0, 110 + j), 1200), a, .030, p) for j, (a, p) in enumerate(((54.9, -.3), (55.3, .2), (55.7, -.1), (56.1, .3)))]; fx.add(creak(.22, 1.0, 180, 41), 55.1, .012, 0)
# 29. no enemy army, no battlefield ... rabbits
[run(56.5 + k * .0, 57.64, 1, .0001, 90) for k in range(1)]; [[fx.add(low(boot(1.0, 120 + 7 * j + k), 1500), 56.56 + .27 * j + .018 * hsh(j, k), .030, -.6 + .24 * k) for k in range(6)] for j in range(4)]; [fx.add(jingle(1.0, 30 + j), 56.66 + .27 * j, .006, .3) for j in range(4)]; fx.add(cannon(1.0), 57.70, .070, -.2); fx.add(low(cannon(1.0, 8), 200), 58.04, .040, .5)
tw(58.4, 59.9, .008, 61, .5); munch(58.5, 60.0, 4.4, .030, 13, 0); herd(58.5, 60.0, 6, 9, .022, 59, .8, .4)
# 30. the last chase: coach and four, and everything behind it
team4(60.02, 63.66, .034, 3, 0, 2.5); fx.add(fade(wheels(3.7, 1.0, 21), .05, .1), 59.98, .050, .1); [fx.add(low(rattle(.3, 1.0, 40 + j), 3000), 60.1 + .36 * j, .016, .3 * (-1) ** j) for j in range(10)]; [fx.add(jingle(1.0, 50 + j), 60.05 + .4 * j, .012, .3 * (-1) ** j) for j in range(9)]; herd(60.02, 63.62, 64, 104, .060, 61, 1.0)
[fx.add(whipcrack(1.0, 9 + j), a, .050, .2) for j, a in enumerate((60.5, 62.1))]; Y(60.28, .8, 300, .034, .3, 'a', .4, 71); Y(61.18, .7, 250, .030, -.1, 'e', .5, 72, HEY); Y(61.56, .8, 390, .028, .4, 'a', .2, 73, UPS); Y(62.24, .76, 330, .030, .2, 'a', .4, 74); Y(62.98, .7, 280, .034, -.1, 'a', .5, 75, DN); cloth((60.3, 61.1, 61.9, 62.7), .014, 190)
# 31. the hat
fx.add(fade(wind(1.6, 1.0, 14, 380), .1, .4), 63.66, .010, 0); tw(63.7, 64.9, .007, 71, .5); fx.add(squeak(1.0, 5, 2200), 64.18, .016, 0); herd(63.62, 64.6, 8, 3, .018, 63, .8, .4); munch(64.5, 65.2, 5, .016, 15, 0)
'''
LIB = open('muslib.txt').read()
MUS = LIB + open('nm/muslib2.txt').read() + open('nm/ins2.txt').read() + r'''
def nhorn(f, d, v=.2, mute=1.0):   # a natural hunting horn: round, brassy when pushed, a little late to speak
    n = int((d + .12) * SR); t = tt(n); fr = f * (1 - .035 * np.exp(-t / .022)) * (1 + .003 * np.sin(2 * np.pi * 4.8 * t) * np.clip((t - .25) / .3, 0, 1)); ph = 2 * np.pi * np.cumsum(fr) / SR; b = (.45 + .55 * np.exp(-t / .10)) * mute
    x = sum(np.sin(k * ph + .2 * k) * a * b ** (k * .30) for k, a in ((1, 1), (2, .85), (3, .62), (4, .42), (5, .28), (6, .18), (7, .11), (8, .07))); return v * norm(x) * seg(n, .022, .12)
def cemb(f, d=1.1, v=.2):   # a harpsichord: two plucked strings an octave apart and the click of the jack
    x = pluck(f, d, .92, .9950); y = pluck(f * 2.002, d, .95, .992)[:len(x)]; x = x + .55 * np.pad(y, (0, len(x) - len(y))); n = len(x); x = filt(x, 140, 9500, 2) + .05 * filt(np.random.default_rng(3).standard_normal(n), 2500, 8000) * np.exp(-tt(n) * 260); return v * norm(x) * seg(n, .001, .10)
def snr(vel=1.0, seed=1, d=.16): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(.8 * filt(r.standard_normal(n), 900, 8500) * np.exp(-t * 26) + .7 * np.sin(2 * np.pi * np.cumsum(205 * (1 + .4 * np.exp(-t * 60))) / SR) * np.exp(-t * 24))
H = lambda seq, t0, bt, v=.24, pan=-.2, mute=1.0: [put(nhorn(hz(a), d * bt, v, mute), t0 + b * bt, 1.0, pan) for a, b, d in seq]
H2 = lambda seq, t0, bt, v=.24: (H(seq, t0, bt, v, -.3), H([(HARM.get(a, a), b, d) for a, b, d in seq], t0 + .008, bt, v * .75, .3))
HARM = {'D5': 'A4', 'A4': 'F#4', 'F#4': 'D4', 'E4': 'A3', 'D4': 'A3', 'F4': 'D4', 'C#5': 'A4', 'G4': 'E4', 'A3': 'A3', 'F#5': 'D5', 'E5': 'A4', 'F5': 'D5'}
cb = lambda seq, t0, bt, v=.2, pan=.15: [put(cemb(hz(a), max(.5, d * bt * 1.6), v), t0 + b * bt, 1.0, pan) for a, b, d in seq]
cbc = lambda ch, t, v=.14, d=.8, dt=.012: [put(cemb(hz(a), d, v), t + dt * j, 1.0, -.1 + .08 * j) for j, a in enumerate(ch)]
pz2 = lambda seq, t0, bt, v=.28, pan=.1: [put(pizz(hz(a), vel=v * g), t0 + b * bt, 1.0, pan) for a, b, g in seq]
cele = lambda seq, t0, bt, v=.2, pan=.12: [put(celesta(hz(a), max(.8, d * bt * 1.8), v), t0 + b * bt, 1.0, pan) for a, b, d in seq]
def hunt(t0, t1, roots, e=.13, v=.24, full=1.0, grow=0.0, minor=True):   # the chase engine, in 6/8: low strings, galloping blocks, drums. e = one eighth note
    N8 = int(round((t1 - t0) / e)); pat = (0, 12, 7, 12, 7, 12)
    for j in range(N8):
        r = roots[min(len(roots) - 1, j * len(roots) // N8)]; a = t0 + j * e; g = (1 + grow * j / N8) * (1.15 if j % 3 == 0 else .72); put(filt(strings([hz(r) * 2 ** (pat[j % 6] / 12)], e * 1.4, 1.0, .010, .06, 1900), 45, 3600), a, v * g, .12 * (-1) ** j)
        if j % 3 == 0: put(timp(hz(r) if hz(r) < 90 else hz(r) / 2, .42 * full * (1 + grow * j / N8), .5), a); put(woodblock(.07 * full, 640), a, 1.0, -.3)
        if j % 3 == 2: put(woodblock(.045 * full, 840), a, 1.0, .3)
        if j % 6 == 3: put(snr(.10 * full, 30 + j, .10), a, 1.0, .1)
        if full > .8 and j % 3: put(snr(.028, 90 + j, .05), a, 1.0, .15)
# tune one, the hunting call (eighth notes)
CALL = [('D4', 0, 1.8), ('A3', 2, .9), ('D4', 3, .9), ('E4', 4, .9), ('F#4', 5, .9), ('A4', 6, 2.7), ('F#4', 9, .9), ('E4', 10, .9), ('D4', 11, .9), ('A4', 12, 2.8)]
# tune two, the rabbits' figure: hop, hop, hop-skip-and-a-jump
HOPF = [('A4', 0, 1), ('D5', 2, .8), ('B4', 3, 1), ('E5', 5, .8), ('C#5', 6, 1), ('D5', 7, .7), ('E5', 8, .8), ('F#5', 9, 1)]
HOPM = [('A4', 0, 1), ('D5', 2, .8), ('A#4', 3, 1), ('E5', 5, .8), ('C#5', 6, 1), ('D5', 7, .7), ('E5', 8, .8), ('F5', 9, 1)]
# the scurry: the rabbits' figure filled in, for fast fiddles
SCUR = [('D5', 0, .9), ('E5', 1, .9), ('F5', 2, .9), ('A5', 3, 1.8), ('F5', 5, .9), ('E5', 6, .9), ('D5', 7, .9), ('C#5', 8, .9), ('E5', 9, 1.8), ('A4', 11, .9), ('A#4', 12, .9), ('C5', 13, .9), ('D5', 14, .9), ('F5', 15, 1.8), ('D5', 17, .9), ('C#5', 18, .9), ('B4', 19, .9), ('A4', 20, .9), ('D5', 21, 2.6)]
SCU2 = [(a.replace('F5', 'F#5').replace('A#4', 'B4').replace('C5', 'C#5'), b, d) for a, b, d in SCUR]
wv = lambda seq, k=1: [(a, b, k) for a, b, d in seq]
# 1. hook: in the middle of it
hunt(0.0, .92, ['D2', 'D2', 'A#1'], .115, .30, 1.15); put(cymbal(.40, 1.6), 0, 1.0, .2); put(timp(hz('D2'), 1.0), 0); br([('D4', 0, 1.6), ('F4', 2, .9), ('A4', 3, 2.6), ('G#4', 6, 1.8)], 0, .115, .30, -.2, 3000); fids(cut(SCUR, 0, 8), 0, .115, .15, -5)
put(rev_cymbal(.5, .18), .42); st(['D2', 'A2', 'F3', 'G#3'], .92, .5, .26, .01, .2, 1300); put(boom(1.2, 1.0), .92, .34); [put(pizz(hz(x), vel=.20), 1.10 + .12 * j, 1.0, -.3 + .2 * j) for j, x in enumerate(('A5', 'F5', 'D5', 'A4'))]
# 2. the plan: trumpets of the mind, on a harpsichord and a very proud horn
e = 1.72 / 12; put(timp(hz('D2'), .8), 1.60); put(cymbal(.20, 1.3), 1.60, 1.0, .2); H2(cut(CALL, 0, 12), 1.60, e, .27); [cbc(c, 1.60 + 3 * e * j, .11) for j, c in enumerate((['D3', 'A3', 'D4', 'F#4'], ['D3', 'A3', 'D4', 'F#4'], ['A2', 'A3', 'C#4', 'E4'], ['A2', 'A3', 'C#4', 'G4']))]; st(['D3', 'F#3', 'A3'], 1.60, .8, .16, .03, .1, 1900); st(['A2', 'E3', 'A3', 'C#4'], 2.46, .8, .16, .03, .1, 1900)
# 3. the aim ... the ears
creep(3.36, 4, .25, ['D2', 'D2', 'A1', 'A1'], .30); H([('D4', 0, .9), ('A3', 2, .5)], 3.40, .13, .12); pz2(HOPF[:5], 3.94, .085, .22); put(tremolo(['A4', 'E5'], .7, .10, 11, 2600, .12, .1), 4.34); put(wah('D4', 'C4', 4.44, .5, .24) or np.zeros(8), 4.4); put(rev_cymbal(.5, .30), 4.66)
# 4. the chase
e = .129; hunt(5.14, 7.72, ['D2', 'D2', 'A#1', 'A#1', 'D2', 'G1', 'A1'], e, .27, 1.0, .15); put(cymbal(.34, 1.8), 5.14, 1.0, .2); put(timp(hz('D2'), .9), 5.14); fids(cut(SCUR, 0, 20), 5.14, e, .16, -5); br([('D4', 0, 2.6), ('F4', 3, 2.6), ('F4', 6, 1.8), ('D4', 8, .9), ('G4', 9, 2.6), ('F4', 12, 1.8), ('E4', 14, .9), ('C#4', 15, 2.6)], 5.14, e, .20, -.2, 2400)
# 5. the strange incident: a small salon
q = 2.33 / 12; [cbc(c, 7.72 + 3 * q * j, .10) for j, c in enumerate((['D3', 'A3', 'D4'], ['B2', 'F#3', 'D4'], ['G2', 'G3', 'B3'], ['A2', 'E3', 'C#4']))]; tune(bassoon, [('D3', 0, 1.8), ('F#3', 2, .9), ('A3', 3, 1.8), ('F#3', 5, .9), ('G3', 6, .9), ('F#3', 7, .9), ('E3', 8, .9), ('A3', 9, 1.8)], 7.72, .22, q, -.2); pz2(cut(HOPF, 0, 9), 8.3, q, .16); put(timp(hz('D2'), .5), 7.74)
# 6. the chief of staff: a self-important little march
q = 2.9 / 8; [put(tuba(hz(x), q * .7, .24), 10.05 + q * j, 1.0, -.2) for j, x in enumerate(['D2', 'A1', 'D2', 'A1', 'G1', 'D2', 'A1', 'A1'])]; [put(snr(.05 if k else .08, 40 + 4 * j + k, .09), 10.05 + q * (j + (0, .5, .75)[k]), 1.0, .2) for j in range(8) for k in range(3)]; tune(bassoon, [('D3', 0, .7), ('D3', .75, .2), ('F#3', 1, .9), ('A3', 2, .7), ('F#3', 2.75, .2), ('D3', 3, .9), ('B3', 4, .7), ('A3', 4.75, .2), ('G3', 5, .45), ('F#3', 5.5, .45), ('E3', 6, 1.4)], 10.05, .27, q, .15); H([('A4', 3.5, .2), ('A4', 3.75, .2), ('D5', 4, .9), ('A4', 6, .2), ('A4', 6.25, .2), ('A4', 6.5, .9)], 10.05, q, .13)
# 7. the plan on paper: a hop for every piece
[put(pizz(hz(x), vel=.32), a, 1.0, p) for x, a, p in (('D4', 12.76, -.3), ('F#4', 12.90, 0), ('A4', 13.05, .3), ('D5', 13.46, .1), ('E5', 13.68, .25))]; q = .23; creep(12.98, 8, q, ['D2', 'D2', 'G2', 'A2'], .26, .05); hrp(['A4', 'B4', 'C#5', 'E5', 'F#5', 'A5'], 13.76, .07, .15); H([('A3', 0, .9), ('D4', 1, .9), ('E4', 2, .9), ('F#4', 3, 1.4)], 14.10, .15, .14)
# 8. the farms: a country jig
e = 2.68 / 18; [(put(ub(hz(b), .3, .34), 14.82 + 3 * e * j), put(brush(.09), 14.82 + 3 * e * j + 2 * e, 1.0, .25), stab(['A3', 'D4', 'F#4'] if b[0] in 'DB' else ['B3', 'D4', 'G4'] if b[0] == 'G' else ['A3', 'C#4', 'E4'], 14.82 + 3 * e * j + 2 * e, .10)) for j, b in enumerate(['D2', 'D2', 'G2', 'D2', 'G2', 'A1'])]
JIG = [('F#4', 0, .9), ('E4', 1, .9), ('F#4', 2, .9), ('A4', 3, 1.8), ('D5', 5, .9), ('B4', 6, .9), ('A4', 7, .9), ('G4', 8, .9), ('F#4', 9, 1.8), ('D4', 11, .9), ('G4', 12, .9), ('A4', 13, .9), ('B4', 14, .9), ('C#5', 15, .9), ('B4', 16, .9), ('E5', 17, .9)]; fids(JIG, 14.82, e, .17, -5); tune(recorder, JIG[6:], 14.82, .08, e, -.3)
# 9. everything seemed ready: the call, whole and shining
e = 1.72 / 13; H2(CALL, 17.52, e, .25); put(timp(hz('D2'), .7), 17.52); put(cymbal(.18, 1.2), 17.52, 1.0, .2); st(['D3', 'F#3', 'A3'], 17.52, .75, .18, .03, .1, 2000); st(['G2', 'D3', 'B3'], 18.30, .4, .18, .03, .1, 2000); st(['A2', 'E3', 'C#4', 'G4'], 18.70, .46, .20, .03, .08, 2200); [put(snr(.05, 200 + j, .07), 18.72 + .055 * j, .6 + .05 * j, .1) for j in range(8)]
# 10. but: one mistake
put(pizz(hz('D2'), vel=.40), 19.31); tune(bassoon, [('G#3', 0, .4), ('G3', .5, .4), ('F3', 1, .4), ('E3', 1.5, .4), ('D#3', 2, 1.1)], 19.34, .26, .36, -.2); pz2([('A4', 0, 1), ('D5', 1.5, .8), ('G#4', 2, 1), ('D5', 3.5, .8)], 19.34, .22, .24); wah('F4', 'E4', 20.58, .34, .26); wah('D#4', 'D4', 20.98, .56, .26); put(timp(hz('G#1'), .5), 20.58)
# 11. tame: a lullaby
q = 1.84 / 6; put(pad(['D3', 'A3', 'F#4'], 1.7, .8, .15, .3), 21.62, .26); cele([('F#5', 0, .9), ('A5', 1, .45), ('G5', 1.5, .45), ('F#5', 2, .9), ('D5', 3, .9), ('E5', 4, .45), ('F#5', 4.5, .45), ('A5', 5, .9)], 21.64, q, .22); [put(harp(hz(x), 1.0, .12), 21.62 + q * j, 1.0, -.2) for j, x in enumerate(['D3', 'A3', 'F#4', 'G3', 'D4', 'A3'])]
# 12. wild: gone
put(tremolo(['D3', 'A3', 'F4'], .55, .16, 13, 1700, .1, .05), 23.48); fids([(x, j, .9) for j, x in enumerate(['D5', 'E5', 'F5', 'G5', 'A5', 'B5', 'C#6', 'D6'])], 24.00, .05, .17, -5); put(timp(hz('D2'), .7), 24.02); put(cymbal(.12, .8), 24.4, 1.0, .4)
# 13. the cages
put(timp(hz('D2'), .6), 24.90); [put(timp(hz('D2'), .14 + .02 * j, .3), 24.92 + .075 * j) for j in range(14)]; st(['D3', 'A3', 'D4'], 24.90, 1.05, .18, .3, .1, 1700); [put(pizz(hz(x), vel=.24), 24.92 + d, 1.0, -.5 + .1 * j) for j, (x, d) in enumerate(zip(['D4', 'A4', 'F#4', 'D5', 'A4', 'E5', 'F#5', 'A5'], (0, .1, .2, .28, .42, .5, .62, .75)))]; H([('A4', 0, .9), ('D5', 1, 1.6)], 25.54, .16, .20)
# 14. nobody runs: one held breath
put(tremolo(['A5', 'E6'], 1.5, .07, 9, 5200, .2, .2), 26.16); pz2([('D4', 0, 1), ('D4', 3, .7), ('D4', 6, .5)], 26.20, .17, .26); put(wah('A3', 'G#3', 27.14, .5, .18) or np.zeros(8), 27.1); [put(pizz(hz(x), vel=.16), 26.94 + .06 * j, 1.0, -.5 + .14 * j) for j, x in enumerate(['E5', 'F5', 'G5', 'A5', 'A#5', 'C6'])]; put(boom(1.0, 1.0), 27.50, .16)
# 15-16. and here they come
e = 3.96 / 30; hunt(27.90, 29.72 + .02, ['D2', 'D2', 'D2', 'A#1'], e, .18, .6, .6); pz2(wv(HOPM), 27.9, e, .24); put(riser(1.6, .25, 200, 3000), 28.1, .12); hunt(29.74, 31.84, ['D2', 'D2', 'A#1', 'G1', 'A1'], e, .25, .95, .25); put(cymbal(.26, 1.6), 29.74, 1.0, .2); fids(cut(SCUR, 0, 16), 29.74, e, .14, -5); H([('D4', 0, 1.8), ('A3', 2, .9), ('D4', 3, .9), ('E4', 4, .9), ('F4', 5, .9), ('A4', 6, 2.7), ('G4', 9, .9), ('F4', 10, .9), ('E4', 11, .9), ('A4', 12, 2.5)], 29.74, e, .20)
# 17. confused
creep(31.90, 8, .28, ['D2', 'C#2', 'C2', 'B1'], .30, .08); tune(clar, [('A4', 0, .5), ('D5', 1, .5), ('G#4', 2, .5), ('C#5', 3, 1.2)], 32.02, .18, .28, .2); tune(bassoon, [('F3', 4.5, .5), ('G#3', 5.2, .5), ('B3', 6, 1.3)], 31.96, .24, .28, -.2)
# 18. surrounded: the figure goes round and round
e = 2.9 / 24; ost(34.22, 37.10, ['D2', 'D#2', 'E2', 'F2'], e, .17, .5); [pz2(wv([(a, b, 1) for a, b, d in HOPM[:5]]), 34.22 + 6 * e * k, e, .20 + .02 * k, (-.5, .5, -.5, .5)[k]) for k in range(4)]; put(tremolo(['D4', 'F4', 'G#4'], 2.6, .15, 12, 2200, 1.6, .1), 34.4); put(timp(hz('D2'), .6), 34.22); put(timp(hz('F2'), .6), 36.4); put(rev_cymbal(.6, .16), 36.52)
# 19-20. ankles, and a flat refusal
e = .15; pz2([('D5', 0, 1), ('A4', 1, .7), ('E5', 2, 1), ('A4', 3, .7), ('F5', 4, 1), ('A4', 5, .7), ('G5', 6, 1)], 37.18, e, .28); [put(ub(hz(x), .3, .34), 37.18 + 2 * e * j) for j, x in enumerate(['D2', 'A1', 'D2', 'A1'])]
q = .33; [put(tuba(hz(x), q * .6, .30), 38.40 + q * j, 1.0, -.2) for j, x in enumerate(['D2', 'D2', 'D2', 'A#1', 'A1', 'D2'])]; tune(bassoon, [('D3', 0, .45), ('D3', .5, .45), ('D3', 1, .9), ('D3', 2, .45), ('C#3', 2.5, .45), ('D3', 3, .9), ('D3', 4.4, .5)], 38.40, .28, q, .2); [put(woodblock(.07, 900), 38.40 + q * (j + .5), 1.0, .3) for j in range(5)]
# 21. the men try everything
q = .25; [put(snr(.11 if j % 4 == 0 else .05, 50 + j, .10), 40.36 + q / 2 * j, 1.0, .15) for j in range(16)]; br([('D4', 0, .4), ('D4', .75, .2), ('F4', 1, .9), ('A4', 3.2, .9), ('G4', 4.6, .4), ('F4', 5.2, .4), ('D4', 6.4, .9)], 40.36, q, .24, -.2, 2600); [put(timp(hz(x), .55), 40.36 + 4 * q * j) for j, x in enumerate(['D2', 'A1'])]; ost(40.36, 42.3, ['D2', 'D2', 'G2', 'A2'], q / 2, .12)
# 22. and they keep coming
e = 2.0 / 16; hunt(42.36, 44.36, ['D2', 'D#2', 'E2', 'F2', 'G2', 'A2'], e, .20, .7, .7); fids([(x, j, .9) for j, x in enumerate(['D5', 'E5', 'F5', 'D5', 'E5', 'F5', 'F5', 'G5', 'G#5', 'F5', 'G5', 'G#5', 'A5', 'A#5', 'A5', 'C#6'])], 42.36, e, .13, -5); put(riser(1.9, .25, 200, 4200), 42.44, .12)
# 23-24. the retreat: the horn call, in a hurry, in the wrong key, going the other way
e = 4.3 / 34; put(cymbal(.36, 1.8), 44.46, 1.0, .2); hunt(44.46, 48.76, ['D2', 'D2', 'A#1', 'A#1', 'G1', 'A1', 'D2', 'D2', 'A#1', 'G1', 'A1', 'A1'], e, .26, 1.0, .1); fids(SCUR, 44.46, e, .15, -5); fids(cut([(a, b, d) for a, b, d in SCUR], 0, 10), 44.46 + 24 * e, e, .15, -5); H2([('A4', 0, 2.6), ('F4', 3, .9), ('E4', 4, .9), ('D4', 5, .9), ('A4', 6, 2.6), ('D5', 9, 2.4), ('A4', 12, .9), ('F4', 13, .9), ('E4', 14, .9), ('D4', 15, 2.4), ('A4', 18, 2.6), ('G4', 21, 1.8), ('E4', 23, .9), ('F4', 24, 2.6), ('E4', 27, .9), ('D4', 28, .9), ('C#5', 30, 2.8)], 44.46, e, .19); put(timp(hz('D2'), 1.0), 48.80); st(['D2', 'A2', 'D3', 'F3'], 48.80, .10, .26, .008, .18, 2200)
# 25. think about that
cbc(['D3', 'A3', 'F4', 'C5'], 49.02, .14, 1.4, .05); cbc(['A#2', 'F3', 'D4', 'A4'], 49.56, .12, 1.0, .05); put(pad(['D3', 'A3', 'F4'], 1.1, .8, .1, .2), 48.96, .20)
# 26. the conqueror, in full
q = 2.4 / 6; put(timp(hz('D2'), .9), 50.04); put(cymbal(.30, 2.0), 50.04, 1.0, .2); [st(c, 50.04 + 2 * q * j, 2 * q * .9, .30, .03, .15, 2400) for j, c in enumerate((['D2', 'A2', 'D3', 'F#3', 'D4'], ['G2', 'D3', 'G3', 'B3', 'D4'], ['A2', 'E3', 'A3', 'C#4', 'E4']))]; br([('D4', 0, .9), ('A4', 1, 1.4), ('F#4', 2.5, .45), ('G4', 3, .9), ('B4', 4, .9), ('A4', 5, .9)], 50.04, q, .34, -.15, 3000); H2([('D4', 0, .45), ('D4', .5, .2), ('D4', .75, .2), ('A4', 1, 1.8), ('D5', 3, 1.8), ('E5', 5, .9)], 50.04, q, .20); [put(timp(hz('A1'), .3 + .03 * j, .35), 51.64 + .1 * j) for j in range(8)]
# 27. ... reportedly forced to retreat
[put(wah(a, b, t, d, .30) or np.zeros(8), t) for a, b, t, d in (('D4', 'C#4', 52.50, .42), ('C4', 'B3', 52.98, .42), ('A#3', 'A3', 53.46, .42), ('G#3', 'D3', 53.96, .66))]; creep(52.48, 8, .27, ['D2', 'C2', 'A#1', 'A1'], .30, .07); pz2(wv(HOPM[:6]), 53.2, .12, .18, .3)
# 28. hungry rabbits: their tune, pleased with itself
e = 1.8 / 12; pz2(wv(HOPF), 54.68, e, .28); cele([(a, b, d) for a, b, d in HOPF], 54.68, e, .13); [put(ub(hz(x), .3, .32), 54.68 + 3 * e * j) for j, x in enumerate(['D2', 'G1', 'A1', 'D2'])]; tune(bassoon, [('D3', 9.6, .8), ('A2', 10.6, .8)], 54.68, .24, e, -.2)
# 29. no enemy army (fife and drum, cut off) ... no battlefield (a distant gun) ... rabbits
q = .27; [put(snr(.14 if j % 4 == 0 else .07, 60 + j, .10), 56.54 + q / 4 * j, 1.0, .1) for j in range(16)]; tune(recorder, [('D5', 0, .45), ('F#5', .5, .2), ('A5', .75, .2), ('D6', 1, .9), ('A5', 2, .45), ('F#5', 2.5, .2), ('E5', 2.75, .2), ('D5', 3, .9)], 56.54, .22, q, -.2); [put(bdrum(.34), 56.54 + q * j) for j in range(4)]; put(pad(['D2', 'A2', 'C3'], .6, .9, .05, .1), 57.70, .28)
pz2([('D4', 0, 1), ('A4', 2, .8), ('D4', 6, 1), ('A4', 8, .8)], 58.92, .12, .22)
# 30. the last chase, in the major: it is the rabbits' tune now
e = 3.6 / 30; put(cymbal(.44, 2.0), 60.04, 1.0, .2); put(timp(hz('D2'), 1.0), 60.04); hunt(60.04, 63.64, ['D2', 'D2', 'G1', 'A1', 'D2', 'B1', 'G1', 'G1', 'A1', 'A1'], e, .28, 1.15, .15); fids(SCU2, 60.04, e, .18, -5); fids(cut([(a, b, d) for a, b, d in SCU2], 0, 6), 60.04 + 24 * e, e, .18, -5); br([('D4', 0, 2.6), ('F#4', 3, 2.6), ('G4', 6, 2.6), ('E4', 9, 2.6), ('F#4', 12, 2.6), ('D4', 15, 2.6), ('G4', 18, 2.6), ('B4', 21, 2.6), ('A4', 24, 2.6), ('C#5', 27, 2.6)], 60.04, e, .26, -.2, 2800); H2([('A4', 0, .9), ('D5', 2, .9), ('A4', 6, .9), ('D5', 8, .9), ('F#5', 12, 2.6), ('E5', 15, .9), ('D5', 16, .9), ('A4', 17, .9), ('D5', 24, .9), ('D5', 25, .9), ('D5', 26, .9), ('E5', 27, 2.4)], 60.04, e, .18); [put(glock(hz(x), .7, .09), 60.04 + 3 * e * j, 1.0, .3) for j, x in enumerate(['D6', 'F#6', 'D6', 'E6', 'F#6', 'D6', 'B5', 'D6', 'C#6', 'E6'])]
# 31. a hat, and a full stop
put(timp(hz('D2'), 1.0), 63.66); put(cymbal(.24, 1.5), 63.66, 1.0, .2); st(['D2', 'A2', 'D3', 'F#3', 'D4'], 63.66, .16, .32, .008, .25, 2400); br([('D4', 0, .9), ('F#4', 0, .9), ('A4', 0, .9)], 63.66, .2, .22, 0, 2800); pz2([('A4', 0, 1), ('D5', 1, 1), ('F#5', 2, 1)], 64.02, .11, .26); put(pizz(hz('D2'), vel=.46), 64.56); put(pizz(hz('D3'), vel=.34), 64.56); put(pizz(hz('D5'), vel=.24), 64.56); put(glock(hz('D6'), 1.0, .10), 64.56, 1.0, .2)
'''
import re
P2 = P2.replace('48.4', '65.4').replace('FXENV = [(0, 1.3), (65.4, 1.3)]', 'FXENV = [(0, 1.0), (65.2, 1.0), (65.4, 0.3)]')
P3 = P3.replace('48.4', '65.4').replace('v_db - 13 - m_db', 'v_db - 10.5 - m_db').replace('fx.y *= 2.5', 'fx.y *= 3.5')
i = P3.index('IN = [('); j = P3.index('amb = reverb'); P3 = P3[:i] + """OUT = [(-0.3, 10.05, 1), (14.8, 50.02, 1), (52.45, 66, 1)]; bed(air(70, 650), OUT, 0.0050, -0.35); bed(air(90, 1400), OUT, 0.0040, 0.35)   # open air over the park
INS = [(10.05, 14.8, 1), (50.02, 52.45, 1)]; bed(air(60, 420), INS, 0.0050, 0.1); bed(room(DUR, 34)[:N], INS, 0.0040, -0.2)
""" + P3[j:]
P3 = P3.replace('fo = int(1.0 * SR)', 'fo = int(0.25 * SR)')
open('body_main.py', 'w').write(HEAD + P1 + SFX + P2 + MUS + P3)

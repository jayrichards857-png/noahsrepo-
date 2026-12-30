# writes body_main.py for this Short: shared synth helpers (parts.py) + this story's own effects, music and room tones
P1, P2, P3 = eval(open('nm/parts.py').read())
HEAD = '''# ================= THE GREAT STORK DERBY: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, in F: a small Toronto dance band of the 1920s (stride piano, two fiddles, clarinet, muted trumpet, bassoon, upright bass, brushes)
# racing to a wooden gallop. The same tune is also the lullaby: a race and a cradle song are one melody at two speeds.
'''
SFX = r'''
B = 0.5
low = lambda x, f=420: norm(filt(x, 30, f))
def tkk(vel=1.0, f=2500, seed=2): n = int(.07 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 190) + .6 * np.sin(2 * np.pi * f * .43 * t) * np.exp(-t * 120) + .5 * filt(np.random.default_rng(seed).standard_normal(n), 1500, 7000) * np.exp(-t * 260))
def clack(vel=1.0, seed=3): r = np.random.default_rng(seed); n = int(.32 * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((410, 1, 38), (980, .7, 44), (1730, .5, 52), (3120, .3, 60))) + .8 * filt(r.standard_normal(n), 400, 5000) * np.exp(-t * 90))
def ding(vel=1.0, f=2093, d=1.1): n = int(d * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 4.5) + .45 * np.sin(2 * np.pi * f * 2.74 * t) * np.exp(-t * 8) + .2 * np.sin(2 * np.pi * f * 5.3 * t) * np.exp(-t * 16)) * np.minimum(1, (d - t) / .1).clip(0, 1)
def horn2(d=.3, f=330, vel=1.0, seed=4):   # a 1930s car horn: two reeds, nasal and a little sour
    n = int(d * SR); t = tt(n); x = sum((2 * ((q * t + .13 * k) % 1) - 1) for k, q in enumerate((f, f * 1.262))) + .1 * filt(np.random.default_rng(seed).standard_normal(n), 400, 3000); return vel * norm(filt(np.tanh(x * 1.6), 320, 2300, 2)) * seg(n, .012, .05)
def motor(d, f0=24, f1=24, vel=1.0, seed=8):   # an old four-cylinder engine: soft puffs, a valve tick, a low hum
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); ph = np.cumsum(np.linspace(f0, f1, n)) / SR; p = np.exp(-(ph % 1) * 7); return vel * norm(filt(r.standard_normal(n), 60, 900) * p + .30 * filt(r.standard_normal(n), 1400, 4200) * np.exp(-((ph * .5) % 1) * 26) + .5 * np.sin(2 * np.pi * ph * 2) * .4)
def tbell(vel=1.0): n = int(.9 * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((1180, 1, 5), (1790, .6, 7), (2950, .5, 9), (4180, .25, 13))))
def passby(d=1.8, vel=1.0, seed=12): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); e = np.exp(-((t - d / 2) / (d * .2)) ** 2); return vel * norm((filt(r.standard_normal(n), 60, 900) + .4 * filt(r.standard_normal(n), 900, 4000) * e) * e + .5 * motor(d, 40, 30, 1.0, seed) * e)
def traffic(d, vel=1.0, seed=11): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 45, 380) * (.6 + .4 * np.sin(2 * np.pi * .31 * t + seed)) + .25 * filt(r.standard_normal(n), 380, 1600) * (.5 + .5 * np.sin(2 * np.pi * .43 * t)) + .5 * motor(d, 21, 23, 1.0, seed) + .4 * motor(d, 28, 26, 1.0, seed + 1))
def scribble(d, vel=1.0, seed=9): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 1700, 6500) * (.55 + .45 * np.abs(np.sin(2 * np.pi * 9 * t + seed)))) * seg(n, .015, .03)
def popx(vel=1.0, f=520): n = int(.13 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * t / .13)) / SR) * np.exp(-t * 26)) * np.minimum(1, t / .003)
walla = lambda d, seed: fade(murmur(d, 1.0, seed, 9), .15, .25)
grum = lambda d, seed: fade(low(murmur(d, 1.0, seed, 14), 1500), .12, .2)
walkn = lambda t0, t1, seed, vol=.026, dt=.44: [fx.add(low(boot(1.0, seed + j), 2100), t0 + .08 + dt * j, vol * (.8 + .4 * hsh(j, seed)), .06 * (-1) ** j) for j in range(int((t1 - t0 - .05) / dt))]
def coo(vel=1.0, seed=1, f=520):   # a baby's small vowel: one soft voice gliding up and back
    r = np.random.default_rng(seed); d = .34 + .14 * r.random(); n = int(d * SR); t = tt(n); g = f * (1 + .16 * np.sin(np.pi * np.clip(t / d, 0, 1)) + .012 * np.sin(2 * np.pi * 6 * t)); ph = 2 * np.pi * np.cumsum(g) / SR; return vel * norm(np.sin(ph) + .42 * np.sin(2 * ph) + .16 * np.sin(3 * ph) + .05 * filt(r.standard_normal(n), 800, 3000)) * seg(n, .06, .14)
def giggle(vel=1.0, seed=1, f=640):   # a child laughing: a few quick, falling syllables
    r = np.random.default_rng(seed); n = int(.62 * SR); x = np.zeros(n)
    for k in range(5): c = coo(1.0, seed + k, f * (1.12 - .06 * k) * (1 + .04 * r.random())); c = c[:int(.095 * SR)] * seg(int(.095 * SR), .012, .05); i = int(.112 * k * SR); x[i:i + len(c)] += c * (1 - .13 * k)
    return vel * norm(x)
def bulb(vel=1.0, seed=2):   # a press camera: the shutter, then the soft pop of a flashbulb
    r = np.random.default_rng(seed); n = int(.34 * SR); t = tt(n); x = .8 * filt(r.standard_normal(n), 300, 3800) * np.exp(-t * 34) + .5 * np.sin(2 * np.pi * 210 * t) * np.exp(-t * 40); a = shutter(1.0); x[:len(a)] += .8 * a; return vel * norm(x)
def powder(vel=1.0): n = int(.9 * SR); t = tt(n); r = np.random.default_rng(3); return vel * norm(filt(r.standard_normal(n), 120, 5200) * np.exp(-t * 11) + .7 * filt(r.standard_normal(n), 50, 300) * np.exp(-t * 7)) * np.minimum(1, t / .004)
def pram(d, vel=1.0, seed=6):   # hard rubber wheels, wire spokes and a springy frame
    n = int(d * SR); t = tt(n); x = .8 * low(wheels(d, 1.0, seed), 900)[:n]; r = np.random.default_rng(seed)
    for k in range(int(d * 6.4)): i = int((k + .35 * r.random()) / 6.4 * SR); q = tkk(1.0, 2900 + 900 * r.random(), seed + k); m = min(len(q), n - i); x[i:i + m] += .22 * r.random() * q[:m]
    return vel * norm(x)
def rip(vel=1.0, seed=4): r = np.random.default_rng(seed); n = int(.13 * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 1400, 8500) * (.35 + .65 * (np.sin(2 * np.pi * 95 * t + 5 * t * 40) > 0)) * np.interp(t, [0, .02, .10, .13], [0, .6, 1, 0]))
def chalk(d, vel=1.0, seed=4): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 1100, 5200) * (.6 + .4 * np.sin(2 * np.pi * 27 * t)) + .10 * np.sin(2 * np.pi * 2350 * t) * (np.sin(2 * np.pi * 27 * t) > .4)) * seg(n, .01, .03)
def oldphone(d=.9, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm((np.sin(2 * np.pi * 1290 * t) + .8 * np.sin(2 * np.pi * 1615 * t) + .4 * np.sin(2 * np.pi * 3420 * t)) * np.exp(-((t * 21) % 1) * 3.2)) * seg(n, .01, .22)
def pressm(d, vel=1.0, seed=5):   # a rotary press: a heavy turning rumble with a clatter four times a turn
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); p = (t * 4.65) % 1; return vel * norm(filt(r.standard_normal(n), 50, 420) * (.6 + .4 * np.exp(-p * 5)) + .55 * filt(r.standard_normal(n), 900, 4200) * np.exp(-p * 15) + .3 * filt(r.standard_normal(n), 1800, 7000) * np.exp(-((p + .5) % 1) * 22) + .3 * np.sin(2 * np.pi * 58 * t))
def typer(t0, t1, seed, vol, pan):   # a typewriter: uneven keys, a bell, a carriage
    r = np.random.default_rng(seed); a = t0; k = 0
    while a < t1:
        fx.add(tkk(1.0, 1700 + 700 * r.random(), seed + k), a, vol * (.6 + .5 * r.random()), pan); a += .075 + .09 * r.random() + (.16 if r.random() < .12 else 0); k += 1
gasp = lambda seed: shaped(filt(np.random.default_rng(seed).standard_normal(int(.42 * SR)), 700, 3600), [(0, 0), (.22, 1), (.36, .15), (.42, 0)]) * .5
bstep = lambda t0, t1, seed, vol, dt=.40: [fx.add(low(boot(1.0, seed + j), 1700), t0 + .06 + dt * j, vol * (.8 + .4 * hsh(j, seed)), .1 * (-1) ** j) for j in range(int((t1 - t0 - .05) / dt))]
# 1. four prams on one street
fx.add(fade(pram(3.3, 1.0, 6), .02, .15), 0, .070, 0); fx.add(fade(pram(3.3, 1.0, 9), .02, .15), 0, .034, -.5); fx.add(fade(pram(3.2, 1.0, 12), .02, .15), .1, .030, .5); [bstep(a, 3.15, s, .024, .33) for a, s in ((0, 20), (.12, 28), (.21, 36))]
fx.add(fade(walla(3.3, 30), .1, .2), 0, .020, .4); fx.add(fade(claps(3.0, 1.0, 5, 34), .3, .3), .1, .014, -.5); fx.add(bulb(1.0, 2), 1.72, .050, -.5); fx.add(bulb(1.0, 5), 2.5, .036, .5); [fx.add(coo(1.0, s, f), a, .020, p) for s, a, f, p in ((1, .34, 520, -.1), (4, 1.30, 610, .3), (6, 2.62, 560, -.2))]; fx.add(giggle(1.0, 3), 2.05, .010, -.6)
# 2. next door has eight
fx.add(creak(.3, 1.0, 300, 21), 3.16, .014, -.1); [[fx.add(low(boot(1.0, 50 + 7 * k + j), 2300), 3.02 + .27 * k + .15 * j, .020 * (.7 + .5 * hsh(j, k)), .2 - .05 * k) for j in range(7 if k < 7 else 3)] for k in range(8)]; [fx.add(giggle(1.0, 5 + 3 * k, 560 + 50 * k), a, .013, p) for k, (a, p) in enumerate(((3.5, .2), (4.15, -.3), (4.75, .1)))]; fx.add(coo(1.0, 9, 540), 5.12, .022, -.2); fx.add(walla(2.4, 31), 3.15, .007, .5); fx.add(lark(1.0, .8, 3), 3.9, .005, .5)
# 3. the strongroom
[fx.add(tkk(1.0, 1500 + 60 * j, j), 5.60 + .052 * j * (1 + .035 * j), .050, -.1) for j in range(9)]; fx.add(clack(1.0, 3), 6.14, .120, .1); fx.add(low(thud(1.0, 23, 90), 600), 6.14, .080); fx.add(creak(.85, 1.0, 120, 24), 6.20, .026, .05); fx.add(low(wind(1.1, 1.0, 30, 200), 500), 6.1, .016); fx.add(low(thud(1.0, 26, 80), 500), 7.04, .050, -.4); [fx.add(ding(1.0, f, .8), a, .010, p) for f, a, p in ((2793, 6.78, -.2), (3520, 6.98, .2), (4186, 7.22, 0))]; fx.add(low(soft(1.0, 45), 900), 6.55, .020, .4); fx.add(silk(.4, 1.0, 62), 6.95, .014, .2)
# 4. Bay Street
fx.add(fade(traffic(2.1, 1.0, 13), .06, .15), 8.33, .044, -.4); walkn(8.36, 10.24, 60, .032); fx.add(tbell(1.0), 8.52, .022, -.5); fx.add(tbell(1.0), 8.74, .022, -.45); fx.add(passby(1.7, 1.0, 14), 8.6, .032, -.5); fx.add(horn2(.16, 349), 9.44, .008, -.7); fx.add(walla(1.9, 33), 8.36, .010, .5)
# 5. a man enjoying himself
fx.add(scribble(.74, 1.0, 3), 10.26, .044, -.05); fx.add(crackle(1.8, 1.0, 18, 12), 10.24, .010, .5); [fx.add(tkk(1.0, 1400 if j % 2 else 1150, 20 + j), 10.36 + .5 * j, .016, .4) for j in range(4)]; fx.add(low(creak(.25, 1.0, 230, 23), 1500), 11.02, .012, 0); fx.add(tap(1.0), 11.0, .014, -.1)
# 6. an empty chair
fx.add(low(creak(1.1, 1.0, 170, 25), 1600), 12.06, .022, .2); [fx.add(tkk(1.0, 1400 if j % 2 else 1150, 24 + j), 12.36 + .5 * j, .024, .4) for j in range(2)]; fx.add(clack(1.0, 5), 12.95, .040, -.3); fx.add(low(wind(1.7, 1.0, 31, 160), 380), 12.0, .016)
# 7. the first reading
fx.add(paper(1.0, .3), 13.64, .040, 0); fx.add(paper(1.0, .16), 14.7, .018, 0); fx.add(gasp(5), 14.02, .040, .3); fx.add(gasp(8), 14.32, .034, -.3); fx.add(grum(1.6, 35), 14.3, .026, .2); fx.add(crackle(2.3, 1.0, 16, 14), 13.62, .008, .4); [fx.add(tkk(1.0, 1400 if j % 2 else 1150, 30 + j), 13.86 + .5 * j, .010, .4) for j in range(4)]
# 8. line by line
[fx.add(scribble(.38, 1.0, 10 + k), 16.04 + .58 * k, .044, -.15 + .10 * k) for k in range(3)]; fx.add(paper(1.0, .2), 16.0, .016)
# 9. only registered births
fx.add(grum(2.1, 36), 17.9, .012, .3); [(fx.add(stampx(1.0), a, .170, .1), fx.add(low(thud(1.0, 4, 90), 500), a, .070, .1)) for a in (18.42, 19.30)]; fx.add(paper(1.0, .12), 18.8, .016, .1); [fx.add(coo(1.0, s, f), a, .020, p) for s, a, f, p in ((11, 18.05, 560, -.3), (14, 18.92, 490, .4), (17, 19.62, 620, -.1))]; [fx.add(soft(1.0, 40 + j), 18.1 + .55 * j, .010, .3) for j in range(3)]
# 10. ten sheets
[(fx.add(rip(1.0, k), 20.06 + .106 * k, .060, -.25 + .05 * k), fx.add(paper(1.0, .14), 20.14 + .106 * k, .018, .35 * (-1) ** k)) for k in range(10)]; fx.add(low(hiss(1.5, 1.0), 3800), 19.98, .004, .5)
# 11. December
fx.add(fade(low(wind(2.7, 1.0, 33, 420), 1500), .1, .2), 21.40, .022); fx.add(fade(low(traffic(2.6, 1.0, 17), 600), .1, .15), 21.42, .022, -.4); [fx.add(crunch(1.0), 21.55 + .43 * j, .014, .3 * (-1) ** j) for j in range(6)]; [fx.add(paper(1.0, .16), a, v, p) for a, v, p in ((21.5, .024, .1), (21.98, .018, .1), (22.42, .034, .25), (22.9, .016, -.3))]; fx.add(clink(1.0, 5), 22.28, .022, .2); fx.add(walla(2.5, 34), 21.45, .012, .2); fx.add(tbell(1.0), 23.1, .009, -.6)
# 12. off the press
fx.add(fade(pressm(3.3, 1.0, 5), .06, .2), 23.95, .066, .1); fx.add(paper(1.0, .22), 24.74, .040, .1); fx.add(flap(.32, 1.0, 26), 25.0, .034, 0); fx.add(paper(1.0, .16), 25.38, .022, 0)
# 13. washing day
[fx.add(flap(.4, 1.0, 13 + 2 * k), 27.18 + .27 * k, .016, .5 * (-1) ** k) for k in range(5)]; fx.add(fade(low(wind(1.4, 1.0, 37, 500), 1600), .1, .15), 27.12, .014); fx.add(shaped(whoosh(1.2, 1.0), [(0, .2), (.6, 1), (1.2, .1)]), 27.18, .016); [fx.add(low(boot(1.0, 80 + j), 2100), 27.2 + .16 * j, .014, -.2) for j in range(7)]; fx.add(giggle(1.0, 21, 640), 27.62, .014, -.2); fx.add(lark(1.0, .8, 5), 27.5, .006, .5)
# 14. on the front steps
[(fx.add(bulb(1.0, 6 + k), a, .085, p), fx.add(low(thud(1.0, 9, 140), 700), a, .018, p)) for k, (a, p) in enumerate(((28.86, -.4), (29.42, .3), (29.90, .4)))]; fx.add(grum(1.9, 38), 28.42, .018, -.2); fx.add(scribble(.8, 1.0, 31), 28.5, .014, .3); fx.add(scribble(.5, 1.0, 32), 29.7, .012, .3); fx.add(giggle(1.0, 24, 600), 29.1, .010, .1); fx.add(coo(1.0, 19, 540), 30.02, .014, -.2)
# 15. deadline
typer(30.38, 32.1, 40, .044, .25); typer(30.44, 32.1, 41, .024, -.4); typer(30.40, 32.1, 42, .020, .6); fx.add(ding(1.0, 2637, .7), 31.12, .020, .25); fx.add(scrape(.22, 1.0, 6), 31.18, .020, .25); fx.add(oldphone(.7), 31.30, .010, .55); fx.add(walla(1.8, 39), 30.36, .012, -.3); walkn(30.36, 32.1, 72, .018)
# 16. coast to coast
[(fx.add(popx(1.0, 420 * 2 ** (k / 9)), a + .26, .030, p), fx.add(shaped(whoosh(.3, 1.0), [(0, .1), (.2, 1), (.3, .1)]), a, .018, p)) for k, (a, p) in enumerate(((32.28, .3), (32.42, .6), (32.50, -.2), (32.62, -.4), (32.74, -.5), (32.88, -.7), (32.98, .5), (33.06, .4)))]; fx.add(tap(1.0), 32.22, .030, .3); fx.add(walla(1.8, 40), 32.16, .010, -.3); typer(32.2, 33.9, 44, .012, .5)
# 17. time
[fx.add(tkk(1.0, 900 + 40 * (j % 2), 50 + j), 34.0 + 1.68 * (1 - (1 - j / 22) ** .62), .036, 0) for j in range(22)]; fx.add(clack(1.0, 8), 35.70, .070, 0); fx.add(flap(.7, 1.0, 17), 35.18, .034, -.2); fx.add(flap(.6, 1.0, 21), 35.30, .026, .3); fx.add(fade(low(wind(2.3, 1.0, 41, 300), 900), .1, .2), 33.96, .020); fx.add(bigben(174.6, 3.2), 35.16, .070, 0)
# 18. the last nine
fx.add(chalk(.34, 1.0, 4), 36.25, .050, .1); fx.add(tap(1.0), 36.86, .036, .1); fx.add(chalk(.44, 1.0, 5), 36.87, .058, .1); [fx.add(gasp(s), a, .042, p) for s, a, p in ((41, 37.16, -.3), (42, 37.28, .3), (43, 37.38, 0))]; fx.add(grum(1.0, 45), 37.42, .018, .1); fx.add(soft(1.0, 46), 37.5, .020, .2)
# 19. four of them
[fx.add(bulb(1.0, 10 + k), a, .075, p) for k, (a, p) in enumerate(((38.62, .3), (39.20, -.3)))]; fx.add(walla(1.6, 46), 38.3, .016, .3); [fx.add(coo(1.0, s, f), a, .020, p) for s, a, f, p in ((21, 38.42, 520, -.5), (22, 38.80, 580, -.2), (25, 39.12, 500, .2), (28, 39.50, 620, .5))]
# 20. thirty-six children
fx.add(shaped(crowd(2.7, 1.0, 8, 1.1), [(0, .1), (.7, 1), (2.0, .9), (2.7, 0)]), 39.78, .022, .1); fx.add(shaped(claps(2.6, 1.0, 7, 60), [(0, 0), (.5, 1), (2.0, .8), (2.6, 0)]), 39.86, .022, -.2); [fx.add(giggle(1.0, 30 + 3 * k, 560 + 40 * k), a, .012, p) for k, (a, p) in enumerate(((40.0, -.4), (40.52, .4), (41.3, -.1), (41.9, .3)))]; [fx.add(bulb(1.0, 14 + k), a, .055, p) for k, (a, p) in enumerate(((40.7, -.3), (41.2, .3), (41.8, 0)))]; [fx.add(popx(1.0, 440 * 2 ** (k / 6)), a, .030, -.3 + .2 * k) for k, a in enumerate((40.30, 40.45, 40.60, 40.75))]
# 21. four equal heaps
fx.add(gavel(1.0, 2), 42.46, .120, 0); fx.add(gavel(1.0, 3), 42.70, .080, 0); fx.add(grum(1.2, 47), 42.4, .012, .3); [(fx.add(scrape(.42, 1.0, 5 + k), 43.52 + .09 * k, .034, -.4 + .27 * k), fx.add(paper(1.0, .22), 43.94 + .09 * k, .026, -.4 + .27 * k), fx.add(low(soft(1.0, 60 + k), 900), 44.06 + .09 * k, .030, -.4 + .27 * k)) for k in range(4)]; fx.add(scribble(.7, 1.0, 35), 43.0, .010, -.5)
# 22. a banknote on the pavement
fx.add(fade(traffic(2.5, 1.0, 19), .06, .15), 45.02, .030, -.4); fx.add(silk(.4, 1.0, 64), 45.28, .018, -.1); fx.add(paper(1.0, .18), 45.84, .044, -.1); fx.add(flap(.22, 1.0, 26), 46.1, .018, -.1); fx.add(silk(.3, 1.0, 65), 46.05, .014, -.1); [fx.add(low(giggle(1.0, 50 + 4 * k, 205), 1300), 46.05 + .62 * k, .026, .35) for k in range(2)]; fx.add(tbell(1.0), 46.62, .010, -.6); fx.add(walla(2.3, 48), 45.05, .008, -.3)
# 23. a picnic, and a photograph
fx.add(walla(1.0, 49), 47.42, .018, .1); [fx.add(clink(1.0, 6 + k), a, .018, p) for k, (a, p) in enumerate(((47.52, -.3), (47.80, .3), (48.06, 0)))]; [fx.add(lark(1.0, .8, s), a, .008, q) for s, a, q in ((3, 47.5, -.5), (4, 47.9, .5))]; fx.add(giggle(1.0, 60, 620), 47.66, .014, .2); fx.add(powder(1.0), 48.28, .150, -.3); fx.add(shutter(1.0), 48.27, .070, -.2); fx.add(paper(1.0, .3), 48.62, .024, 0)
# 24. the same street
fx.add(fade(pram(4.6, 1.0, 16), .2, .8), 50.06, .026, -.4); fx.add(fade(pram(4.6, 1.0, 18), .2, .8), 50.06, .020, .4); [bstep(a, 54.2, s, .010, .52) for a, s in ((50.1, 90), (50.3, 110))]; fx.add(fade(walla(4.4, 50), .3, 1.0), 50.05, .008, .4); [fx.add(lark(1.0, .8, s), a, .007, q) for s, a, q in ((3, 50.9, .5), (5, 52.4, -.5), (4, 53.5, .3))]; fx.add(silk(.4, 1.0, 66), 51.12, .014, 0); fx.add(coo(1.0, 33, 560), 52.72, .024, -.4); fx.add(giggle(1.0, 63, 600), 53.4, .012, .4); fx.add(low(wind(4.6, 1.0, 43, 420), 1200), 50.0, .008)
'''
LIB = open('muslib.txt').read()
MUS = LIB + r'''
def ub(f, d=.5, v=.4):   # an upright bass, plucked: a round low note with a little finger on it
    n = int((d + .12) * SR); t = tt(n); x = np.sin(2 * np.pi * f * t) + .55 * np.sin(4 * np.pi * f * t) * np.exp(-t * 5) + .28 * np.sin(6 * np.pi * f * t) * np.exp(-t * 8) + .12 * np.sin(8 * np.pi * f * t) * np.exp(-t * 12) + .25 * filt(np.random.default_rng(4).standard_normal(n), 300, 2200) * np.exp(-t * 110)
    return v * norm(x) * np.minimum(1, t / .004) * np.exp(-t * 2.8) * np.clip((d + .12 - t) / .12, 0, 1)
def mt(f, d, v=.25):   # a trumpet in a tight mute
    n = int((d + .07) * SR); t = tt(n); x = brass([f], d + .07, 1.0, .02, .07, 5200)[:n]; x = np.pad(x, (0, n - len(x))); return v * norm(filt(x, 850, 3000, 2) + .22 * filt(x, 200, 900, 2)) * (1 + .10 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - .12) / .15, 0, 1))
def brush(v=.1): return brushes(v, .16)
def brush(v=.1): return brushes(v, .16)
UP = lambda q, s: hz(q) * 2 ** (s / 12)
def fids(seq, t0, bt, v=.20, th=None, pan=.22):   # two fiddles; th = semitones for the second one, note by note (or one number)
    for k, (q, s, d) in enumerate(seq): put(fiddle(hz(q), d * bt * .96, v), t0 + s * bt, 1.0, pan); (th is not None) and put(fiddle(UP(q, th[k] if hasattr(th, '__len__') else th), d * bt * .96, v * .7), t0 + s * bt + .006, 1.0, -pan)
CH = {'F': ('F2', 'C2', ['A3', 'C4', 'F4']), 'Dm': ('D2', 'A1', ['A3', 'D4', 'F4']), 'Gm': ('G2', 'D2', ['A#3', 'D4', 'G4']), 'C7': ('C2', 'G2', ['A#3', 'E4', 'G4']), 'Bb': ('A#1', 'F2', ['A#3', 'D4', 'F4']), 'D7': ('D2', 'A2', ['C4', 'F#4', 'A4']), 'Bbm': ('A#1', 'F2', ['A#3', 'C#4', 'F4']), 'F7': ('F2', 'C2', ['A3', 'D#4', 'F4']), 'G7': ('G1', 'D2', ['B3', 'D4', 'F4']), 'A7': ('A1', 'E2', ['G3', 'C#4', 'E4']), 'Am': ('A1', 'E2', ['A3', 'C4', 'E4'])}
def gallop(t0, n, bt, v=.10, pan=-.3):   # wooden blocks: long-short, long-short, with a lift before every other beat
    for j in range(n): t = t0 + j * bt; put(woodblock(v, 620), t, 1.0, pan); put(woodblock(v * .62, 830), t + bt * .5, 1.0, -pan); put(woodblock(v * .72, 700), t + bt * .75, 1.0, pan)
def stride(chs, t0, bt, v=1.0, br_=1.0, per=2):   # left hand: a bass note, then the chord; brushes on the off-beat
    for j, c in enumerate(chs):
        a, f, ch = CH[c]
        for h in range(per // 2 if per > 1 else 1):
            t = t0 + (per * j + 2 * h) * bt; q = a if h % 2 == 0 else f; put(ub(hz(q), bt * .9, .44 * v), t); put(piano(hz(q), bt * 1.1, .42), t, .20 * v, -.2)
            [put(piano(hz(x), bt * .62, .40), t + bt + .004 * k, .15 * v, -.1 + .12 * k) for k, x in enumerate(ch)]; put(brush(.10 * br_), t + bt, 1.0, .25); put(hat(.03 * br_), t + .5 * bt, 1.0, .3); put(hat(.03 * br_), t + 1.5 * bt, 1.0, .3)
# ---- the tune, in F: a hop up the chord, a dotted tumble back, and off again
T1 = [('C4', 0, .5), ('F4', .5, .5), ('A4', 1, .75), ('G4', 1.75, .25), ('F4', 2, .5), ('A4', 2.5, .5), ('C5', 3, .9)]
T2 = [('D5', 0, .5), ('C5', .5, .5), ('A#4', 1, .75), ('A4', 1.75, .25), ('G4', 2, .5), ('A#4', 2.5, .5), ('D5', 3, .9)]
T3 = [('C5', 0, .5), ('A4', .5, .5), ('F#4', 1, .75), ('A4', 1.75, .25), ('D5', 2, .9), ('C5', 3, .45), ('A#4', 3.5, .45)]
T4 = [('A4', 0, .5), ('G4', .5, .5), ('E4', 1, .75), ('C4', 1.75, .25), ('F4', 2, 1.6)]
H1 = [4, 5, 3, 3, 4, 3, 4]; H2 = [-4, -3, -4, -4, -4, -3, -4]
LUL = [('C5', 0, 1.0), ('F5', 1, .5), ('A5', 1.5, 1.4), ('G5', 3, 1.0), ('F5', 4, .5), ('C6', 4.5, 1.4)]   # the same notes, rocked
plus = lambda seq, k: [(a, b + k, d) for a, b, d in seq]
ticks = lambda t0, n, dt, v=.06: [put(woodblock(v * (1.0 if j % 2 == 0 else .75), 1500 if j % 2 == 0 else 1150), t0 + j * dt, 1.0, -.35) for j in range(n)]
cele = lambda seq, t0, bt, v=.2, pan=.1: [put(celesta(hz(a), max(.8, d * bt * 1.8), v), t0 + b * bt, 1.0, pan) for a, b, d in seq]
# 1. they're off
q = 3.15 / 6; gallop(.02, 6, q, .11); stride(['F', 'F', 'C7'], .02, q, 1.0, .8); fids(T1 + [('D5', 4, .45), ('C5', 4.5, .45), ('A#4', 5, .45), ('G4', 5.5, .45)], .02, q, .22, H1 + [-4, -3, -4, -3]); br([('C4', 0, .2), ('C4', .25, .2), ('F4', .5, .45), ('A4', 1, .9)], .02, q, .20, .3, 3600); put(cymbal(.30, 1.2), .02, 1.0, .2); cele([('F6', 0, .5), ('A6', .3, .5)], 1.40, .5, .16); put(rev_cymbal(.6, .16), 2.55)
# 2. one, two, three ...
q = 2.43 / 5; [put(mar(hz(x), .30), 3.18 + .27 * k, 1.0, .3 - .08 * k) for k, x in enumerate(['F4', 'G4', 'A4', 'A#4', 'C5', 'D5', 'E5', 'F5'])]; [put(ub(hz(x), .24, .42), 3.18 + .54 * k) for k, x in enumerate(['F2', 'D2', 'A#1', 'C2'])]; [put(brush(.09), 3.45 + .54 * k, 1.0, .2) for k in range(4)]; gallop(3.18, 4, .54, .06); hrp(['G5', 'A5', 'C6', 'E6', 'G6'], 5.10, .035, .16); put(celesta(hz('C7'), 1.0, .18), 5.28, 1.0, .1); put(cymbal(.14, .9), 5.12, 1.0, .2)
# 3. the door swings
put(tremolo(['D3', 'F3', 'G#3', 'B3'], 1.05, .20, 11, 1500, .3, .06), 5.58); pz([('D3', 0, .3), ('F3', 1, .3), ('G#3', 2, .3), ('B3', 3, .3)], 5.62, .34, .13); put(riser(.8, .4, 200, 4000), 5.84, .14); put(rev_cymbal(.7, .30), 5.96)
put(brass(['F3', 'C4', 'F4', 'A4'], 1.35, .42, .03, .5, 3000), 6.66, 1.0, -.1); st(['F2', 'C3', 'A3', 'F4', 'A4'], 6.66, 1.6, .28, .05, .4, 2600); put(timp(hz('F2'), .7), 6.66); put(cymbal(.36, 1.9), 6.66, 1.0, .2); put(ub(hz('F1'), 1.0, .46), 6.66); hrp(['F4', 'A4', 'C5', 'F5', 'A5', 'C6', 'F6', 'A6'], 6.70, .05, .18); cele([('C6', 0, .5), ('F6', .5, .5), ('A6', 1, 1.2)], 7.30, .30, .20); put(pad(['C3', 'G3', 'A#3', 'E4'], .9, .7, .2, .1), 7.62, .20)
# 4. Toronto, 1926
q = 1.88 / 4; stride(['F', 'Dm'], 8.36, q, 1.05, 1.0); tune(clar, T1, 8.36, .26, q, .15); tune(mt, [('A4', .5, .4), ('C5', 1, .7), ('C5', 2.5, .4), ('F5', 3, .8)], 8.36, .18, q, -.3); put(cymbal(.24, 1.3), 8.36, 1.0, .2)
# 5. he smiles as he writes
q = 1.78 / 4; [put(pizz(hz(x), vel=.32), 10.24 + q * j, 1.0, -.1) for j, x in enumerate(['D3', 'A2', 'G2', 'C3'])]; [put(pizz(hz(x), vel=.18), 10.24 + q * (j + .5), 1.0, .2) for j, x in enumerate(['F4', 'F4', 'A#3', 'E4'])]; tune(bassoon, [('A2', 0, .45), ('D3', .5, .45), ('F3', 1, .7), ('E3', 1.75, .25), ('D3', 2, .45), ('G3', 2.5, .45), ('A#3', 3, .8)], 10.24, .32, q, -.15); put(celesta(hz('E6'), .8, .15), 11.58, 1.0, .3); put(celesta(hz('F6'), 1.0, .15), 11.70, 1.0, .3)
# 6. and stops
put(pad(['D2', 'A2', 'F3'], 1.5, .9, .25, .4), 12.02, .26); cele([('A5', 0, .8), ('D6', .55, .8), ('F6', 1.1, 1.4)], 12.10, .62, .17, -.1); put(ub(hz('D2'), 1.0, .34), 12.02); st(['D3', 'A3', 'F4'], 12.5, 1.05, .12, .5, .3, 1200)
# 7. the lawyers find out
q = 2.38 / 6; [put(pizz(hz(x), vel=.32), 13.6 + q * j, 1.0, -.1) for j, x in enumerate(['D3', 'A3', 'A#2', 'F3', 'G2', 'A2'])]; [put(pizz(hz(x), vel=.17), 13.6 + q * (j + .5), 1.0, .25) for j, x in enumerate(['F4', 'E4', 'D4', 'D4', 'A#3', 'C#4'])]; tune(clar, [('D4', 0, .4), ('F4', .5, .4), ('A4', 1, .9), ('G#4', 2.1, .3), ('A4', 2.5, .4), ('A#4', 3, .9), ('A4', 4.5, .4), ('G4', 5, .4), ('E4', 5.5, .4)], 13.6, .22, q, .2); wah('A#3', 'A3', 14.05, .34, .22); wah('F3', 'E3', 14.42, .34, .20); put(woodblock(.12, 700), 15.2, 1.0, .3)
# 8. the clause
q = 1.92 / 5; [put(harp(hz(x), 1.0, .22), 16.03 + .344 * k, 1.0, -.3 + .15 * k) for k, x in enumerate(['A#3', 'D4', 'F4', 'A4', 'C5'])]; [put(harp(hz(x), .9, .15), 16.03 + .344 * k + .172, 1.0, -.2 + .15 * k) for k, x in enumerate(['F4', 'A#4', 'C5', 'D5', 'E5'])]; st(['A#2', 'F3', 'D4'], 15.98, 1.05, .17, .3, .15, 1700); st(['C3', 'G3', 'E4', 'A#4'], 16.98, .95, .20, .15, .08, 2000); put(ub(hz('A#1'), .8, .38), 16.0); put(ub(hz('C2'), .8, .38), 16.98); put(vibe(hz('G5'), 1.0, .12), 17.6, 1.0, .1)
# 9. stamped
q = .44; stride(['F', 'Bb'], 17.98, q, .9, .8); put(ub(hz('G1'), .3, .36), 19.74); tune(clar, T1[:6], 17.98, .22, q, .2); [(put(brass(['F3', 'A3', 'C4'], .16, .30, .01, .06, 2800), a, 1.0, -.2), put(tabor(.22, False, 3), a)) for a in (18.42, 19.30)]; [put(tabor(.05 + .012 * j, True, j), 19.66 + .055 * j, 1.0, .15) for j in range(6)]
# 10. ten years in a second and a half
[put(pizz(hz(x), vel=.34), 20.06 + .106 * k, 1.0, .3 * (-1) ** k) for k, x in enumerate(['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'A#4', 'C5', 'D5', 'E5'])]; [put(mar(hz(x), .22), 20.06 + .106 * k, 1.0, -.3 * (-1) ** k) for k, x in enumerate(['C5', 'D5', 'E5', 'F5', 'G5', 'A5', 'A#5', 'C6', 'D6', 'E6'])]; put(tremolo(['C3', 'G3', 'A#3', 'E4'], 1.36, .20, 12, 1900, .7, .06), 20.02); put(riser(1.1, .35, 300, 5000), 20.14, .13); put(timp(hz('C2') * 2, .4), 20.04)
# 11. snow on Bay Street
q = 2.56 / 6; cele(tr(LUL, 0), 21.44, q, .20, .15); st(['F2', 'C3', 'A3', 'F4'], 21.42, 1.3, .20, .25, .2, 1600); st(['A#2', 'F3', 'D4', 'A#4'], 22.68, 1.3, .24, .2, .1, 1900); [put(harp(hz(x), 1.0, .14), 21.42 + q * k * .5, 1.0, -.4 + .07 * k) for k, x in enumerate(['F3', 'C4', 'F4', 'A4', 'F4', 'C4', 'A#3', 'F4', 'A#4', 'D5', 'A#4', 'F4'])]; put(ub(hz('F1'), .9, .38), 21.42); put(ub(hz('A#1'), .9, .38), 22.68); [put(glock(hz('C7'), .5, .04), 21.42 + q * k, 1.0, .4) for k in range(6)]; put(swell_cym(.9, .30), 23.05)
# 12. the presses roll: the whole band
q = 3.16 / 8; gallop(23.98, 8, q, .11); stride(['F', 'D7', 'Gm', 'C7'], 23.98, q, 1.1, 1.1); fids(T1[:5] + [('C5', 2, .5), ('A4', 2.5, .5), ('F#4', 3, .9)] + plus(T2, 4), 23.98, q, .22, 3); put(cymbal(.30, 1.6), 23.98, 1.0, .2)
br([('C4', 3.5, .2), ('C4', 3.75, .2), ('F4', 4, .5), ('A4', 4.5, .5), ('D5', 5, .95), ('C5', 6, .5), ('A#4', 6.5, .5), ('G4', 7, .9)], 23.98, q, .30, .1, 3400); put(cymbal(.32, 1.6), 25.56, 1.0, -.2); put(timp(hz('G2'), .5), 25.56); [put(tabor(.05 + .010 * j, True, j), 25.12 + .055 * j, 1.0, .15) for j in range(8)]
# 13. the washing line
q = 1.28 / 4; hrp(['F4', 'A4', 'C5', 'F5', 'A5', 'C6', 'F6', 'A6'], 27.14, .145, .17); st(['F3', 'C4', 'A4'], 27.14, .66, .18, .1, .1, 1800); st(['F#3', 'C4', 'A4', 'D5'], 27.78, .62, .20, .1, .06, 2000); tune(vibe, [('C5', 0, 1), ('F5', .5, 1), ('A5', 1, 1), ('C6', 2, 1), ('D6', 3, 1)], 27.16, .15, q, .1); put(ub(hz('F2'), .5, .38), 27.14); put(ub(hz('D2'), .5, .38), 27.78)
# 14. flash, flash, flash
q = 1.94 / 4; stride(['Gm', 'C7'], 28.42, q, 1.0, 1.0); tune(clar, T2, 28.42, .24, q, .2); [(put(brass(ch, .20, .30, .01, .08, 3200), a, 1.0, -.2), put(cymbal(.12, .7), a, 1.0, .3)) for a, ch in ((28.86, ['A#3', 'D4', 'G4']), (29.42, ['A#3', 'E4', 'G4']), (29.90, ['C4', 'E4', 'A#4']))]
# 15. the newsroom in sixteenths
q = 1.78 / 4; [put(pizz(hz((['A3', 'C4', 'F4', 'C4'], ['A3', 'C4', 'F4', 'A4'], ['A#3', 'D4', 'F4', 'D4'], ['A#3', 'D4', 'G4', 'A#4'])[j // 4][j % 4]), vel=.24), 30.36 + .25 * q * j, 1.0, .3 * (-1) ** j) for j in range(16)]; [put(ub(hz(x), q * .8, .42), 30.36 + q * k) for k, x in enumerate(['F2', 'C2', 'A#1', 'G1'])]; [put(brush(.09), 30.36 + q * (k + .5), 1.0, .2) for k in range(4)]; tune(mt, [('F4', 0, .45), ('A4', .5, .45), ('C5', 1, .7), ('A4', 1.75, .25), ('D5', 2, .45), ('C5', 2.5, .45), ('A#4', 3, .8)], 30.36, .24, q, -.2)
# 16. from sea to sea
[put(mar(hz(x), .22 + .01 * k), a + .26, 1.0, p) for k, (x, a, p) in enumerate((('C5', 32.28, .3), ('D5', 32.42, .6), ('E5', 32.50, -.2), ('F5', 32.62, -.4), ('G5', 32.74, -.5), ('A5', 32.88, -.7), ('A#5', 32.98, .5), ('C6', 33.06, .4)))]; st(['C3', 'G3', 'E4'], 32.14, .62, .22, .1, .08, 1800); st(['D3', 'A3', 'F4'], 32.74, .50, .25, .08, .08, 2000); st(['E3', 'A#3', 'G4', 'C5'], 33.22, .66, .32, .08, .05, 2600); br([('G4', 1, .4), ('A4', 1.5, .4), ('A#4', 2, .4), ('C5', 2.5, .4), ('E5', 3, .8)], 32.14, .46, .28, .1, 3200); gallop(32.14, 4, .46, .10); [put(tabor(.05 + .010 * j, True, j), 33.30 + .056 * j, 1.0, .15) for j in range(11)]; put(riser(1.0, .4, 300, 6000), 32.90, .16); put(ub(hz('C2'), .5, .44), 32.14); put(ub(hz('D2'), .4, .44), 32.74); put(ub(hz('E2'), .5, .44), 33.22)
# 17. the hour
put(brass(['D3', 'A3', 'D4', 'F4'], .9, .36, .02, .5, 2200), 33.98, 1.0, -.1); put(timp(hz('D2'), .7), 33.98); put(pad(['D2', 'A2', 'D3', 'F3'], 2.2, 1.0, .2, .3), 33.98, .30); put(tremolo(['A3', 'C4', 'D#4', 'F#4'], 1.25, .17, 12, 1700, .8, .2), 34.46); [put(ub(hz('D2'), .3, .34), 34.46 + .5 * k) for k in range(3)]; put(boom(1.8, .7, 60, 32), 35.16, .40); cele([('A5', 0, 1), ('F5', .5, 1.6)], 35.62, .6, .14)
# 18. nine ... and nine again
[put(pizz(hz(x), vel=.30), 36.26 + .30 * k, 1.0, .15 * (-1) ** k) for k, x in enumerate(['D3', 'F3', 'A3', 'D3'])]; put(celesta(hz('A5'), 1.0, .20), 36.60, 1.0, .1); put(tremolo(['D3', 'G#3', 'B3', 'F4'], 1.0, .18, 13, 1700, .5, .05), 36.44); put(celesta(hz('D6'), 1.4, .24), 37.33, 1.0, .1); put(brass(['D3', 'G#3', 'B3', 'F4'], .55, .30, .01, .3, 2400), 37.42, 1.0, -.1); put(timp(hz('D2'), .5), 37.42); wah('F4', 'E4', 37.78, .32, .24)
# 19. one, two, three, four
[(put(horn(hz(x), 1.50 - .28 * k, .24), 38.36 + .28 * k, 1.0, -.4 + .27 * k), put(vibe(hz(y), 1.2, .15), 38.36 + .28 * k, 1.0, -.4 + .27 * k), put(pizz(hz(x) * 1.0, vel=.26), 38.36 + .28 * k)) for k, (x, y) in enumerate((('F3', 'F5'), ('A3', 'A5'), ('C4', 'C6'), ('F4', 'F6')))]; st(['F3', 'A3', 'C4', 'F4'], 39.20, .62, .24, .1, .08, 2100); [put(tabor(.05 + .012 * j, True, j), 39.38 + .055 * j, 1.0, .1) for j in range(8)]
# 20. everybody
q = 2.54 / 6; put(cymbal(.42, 2.2), 39.82, 1.0, .2); put(timp(hz('F2'), .7), 39.82); gallop(39.82, 6, q, .10); stride(['F', 'Bb', 'C7'], 39.82, q, 1.15, 1.1); fids(T1 + [('D5', 4, .5), ('C5', 4.5, .5), ('A#4', 5, .5), ('G4', 5.5, .45)], 39.82, q, .24, H1 + [-4, -3, -4, -3]); br(T1 + [('A#4', 4, .9), ('E4', 5, .9)], 39.82, q, .28, .1, 3200); st(['F2', 'C3', 'A3', 'F4', 'C5'], 39.82, .84, .26, .03, .1, 2400); st(['A#2', 'F3', 'D4', 'A#4'], 40.67, .84, .26, .05, .1, 2400); st(['C3', 'G3', 'E4', 'A#4'], 41.52, .82, .28, .05, .06, 2500); [put(celesta(hz(x), 1.0, .17), a, 1.0, -.3 + .2 * k) for k, (x, a) in enumerate((('F6', 40.30), ('A6', 40.45), ('C7', 40.60), ('F7', 40.75)))]
# 21. four shares
q = 2.68 / 6; st(['A#2', 'F3', 'D4'], 42.40, 1.1, .20, .15, .15, 1700); st(['A2', 'F3', 'C4'], 43.42, .50, .20, .1, .1, 1700); [put(mar(hz(x), .26), 44.02 + .09 * k, 1.0, -.45 + .3 * k) for k, x in enumerate(['C5', 'E5', 'G5', 'A#5'])]; st(['C3', 'G3', 'E4', 'A#4'], 43.94, .50, .22, .08, .06, 2000); st(['F2', 'C3', 'A3', 'F4'], 44.46, .55, .22, .06, .2, 1900); tune(clar, [('D5', 0, .9), ('C5', 1, .45), ('A#4', 1.5, .45), ('A4', 2.3, .8), ('G4', 3.45, .5), ('A4', 4.0, .3), ('F4', 4.62, 1.1)], 42.40, .22, q, .1); [put(ub(hz(x), .5, .38), a) for x, a in (('A#1', 42.40), ('A1', 43.42), ('C2', 43.94), ('F1', 44.46))]
# 22. the joke again
q = 2.38 / 5; [put(pizz(hz(x), vel=.34), 45.04 + q * j, 1.0, -.1) for j, x in enumerate(['D3', 'A2', 'G2', 'C3', 'F2'])]; [put(pizz(hz(x), vel=.19), 45.04 + q * (j + .5), 1.0, .2) for j, x in enumerate(['F4', 'F4', 'A#3', 'E4', 'A3'])]; tune(bassoon, [('A2', 0, .45), ('D3', .5, .45), ('F3', 1, .7), ('E3', 1.75, .25), ('D3', 2, .45), ('G3', 2.5, .45), ('A#3', 3, .8)], 45.04, .32, q, -.15); put(slide(660, 990, .22, .10) if 'slide' in globals() else vibe(hz('E6'), .5, .10), 45.86, 1.0, 0); wah('A4', 'G#4', 46.50, .22, .22); wah('G4', 'F#4', 46.76, .22, .20); put(snap(.10), 47.18, 1.0, .1)
# 23. lunch on the lawn; then only the photograph, and a gramophone in the next room
q = .30; stride(['F', 'C7'], 47.42, .22, .8, .7); tune(clar, [('A5', 0, .5), ('C6', .5, .5), ('A5', 1, .5), ('G5', 1.5, .5), ('E5', 2, .5), ('G5', 2.5, .4)], 47.42, .20, q, .2)
def gramo(x): n = len(x); r = np.random.default_rng(5); y = filt(x, 420, 2700, 2); c = np.zeros(n); c[r.integers(0, n, int(n / SR * 26))] = r.uniform(.2, 1, int(n / SR * 26)); return norm(y) + .10 * filt(c, 900, 6000) / (np.abs(filt(c, 900, 6000)).max() + 1e-9) + .012 * filt(r.standard_normal(n), 1500, 6000)
_g = np.zeros(int(1.72 * SR))
def _pg(x, a): i = int(a * SR); m = min(len(x), len(_g) - i); _g[i:i + m] += x[:m]
q = .28; [_pg(clar(hz(a), d * q * .94, .5), b * q) for a, b, d in T1[:7]]; [_pg(clar(hz(a), d * q * .94, .5), (b + 4) * q) for a, b, d in [('A#4', 0, .75), ('G4', .75, .25), ('F4', 1, 1.0)]]; [_pg(piano(hz(x), .3, .5) * .30, k * 2 * q + (q if h else 0)) for k, (l, ch) in enumerate((('F2', ['A3', 'C4']), ('D2', ['A3', 'D4']), ('C2', ['A#3', 'E4']))) for h in (0, 1) for x in (ch if h else [l])]
put(gramo(_g) * np.interp(np.arange(len(_g)), [0, .05 * SR, 1.5 * SR, 1.72 * SR], [0, 1, 1, 0]) * .30, 48.40, 1.0, 0)
# 24. well, would you?
put(pad(['F2', 'C3', 'A3', 'D4'], 2.2, .8, .3, .4), 50.04, .22); cele([('C5', 0, 1), ('F5', .6, 1), ('A5', 1.2, 1.6)], 50.16, .52, .17); put(ub(hz('F1'), 1.0, .36), 50.10); put(ub(hz('D2'), .9, .34), 51.10); put(pad(['G2', 'D3', 'A#3', 'E4'], 2.0, .8, .3, .5), 51.70, .22); put(ub(hz('C2'), .9, .38), 51.72)
tune(clar, [('G4', 0, .30), ('A#4', .34, .30), ('E5', .68, 1.0)], 52.22, .24, .80, .1); gallop(52.30, 3, .52, .045); cele([('C6', 0, .6), ('E6', .5, .6), ('A#6', 1.0, 1.0)], 53.10, .36, .17); put(harp(hz('F3'), 1.0, .20), 54.02); put(celesta(hz('F6'), .8, .22), 54.02, 1.0, .1); put(ub(hz('F1'), .6, .38), 54.02)
'''
P2 = P2.replace('48.4', '54.8').replace('FXENV = [(0, 1.3), (54.8, 1.3)]', 'FXENV = [(0, 1.0), (53.6, 1.0), (54.6, 0.0), (54.8, 0.0)]')
P3 = P3.replace('48.4', '54.8').replace('MENV = [(0, 1.0), (54.8, 1.0)]', 'MENV = [(0, 1.0), (52.0, 1.0), (52.3, 1.35), (54.2, 1.35), (54.72, 0.0), (54.8, 0.0)]').replace('v_db - 13 - m_db', 'v_db - 10.5 - m_db')
i = P3.index('IN = [('); j = P3.index('amb = reverb')
P3 = P3[:i] + """OUT = [(-0.3, 5.58, 1), (8.36, 10.24, 1), (21.42, 23.98, 1), (27.14, 30.36, 1), (33.98, 36.24, 1), (38.32, 42.36, 1), (45.04, 48.3, 1), (50.04, 54.6, 1)]; bed(air(70, 650), OUT, 0.0050, -0.35); bed(air(90, 1400), OUT, 0.0036, 0.35)   # open air
INS = [(5.58, 8.36, 1), (10.24, 21.42, 1), (23.98, 27.14, 1), (30.36, 33.98, 1), (36.24, 38.32, 1), (42.36, 45.04, 1), (48.3, 50.04, .7)]; bed(air(60, 420), INS, 0.0050, 0.1); bed(room(DUR, 34)[:N], INS, 0.0036, -0.2)
""" + P3[j:]
open('body_main.py', 'w').write(HEAD + P1 + SFX + P2 + MUS + P3)

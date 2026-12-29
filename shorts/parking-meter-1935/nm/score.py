# writes body_main.py for this Short: shared synth helpers (parts.py) + this story's own effects, music and room tones
P1, P2, P3 = eval(open('nm/parts.py').read())
HEAD = '''# ================= THE PARK-O-METER: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, in G: a small western-swing band of the 1930s (two fiddles, clarinet, muted trumpet, tenor banjo, upright bass, brushes)
# over the tick of the meter's own clockwork. The same tune crosses four eras in four bands, and at the end it is left as an open question.
'''
SFX = r'''
B = 0.5
low = lambda x, f=420: norm(filt(x, 30, f))
def coin(vel=1.0, seed=1):   # a nickel through the slot: a scrape, a ring, then three knocks on its way down inside the casing
    r = np.random.default_rng(seed); n = int(.75 * SR); t = tt(n); x = .35 * filt(r.standard_normal(n), 2500, 9000) * np.exp(-((t - .03) / .02) ** 2)
    for a, g, f, k in ((.05, 1, 5150, 30), (.13, .8, 3900, 34), (.205, .9, 2900, 26), (.30, .6, 2300, 24)):
        i = int(a * SR); m = n - i; q = t[:m]; x[i:] += g * (np.sin(2 * np.pi * f * q) + .6 * np.sin(2 * np.pi * f * 1.47 * q) + .3 * np.sin(2 * np.pi * f * 2.09 * q)) * np.exp(-q * k) + g * .7 * filt(r.standard_normal(m), 300, 1800) * np.exp(-q * 70)
    return vel * norm(x) * np.minimum(1, (t[-1] - t) / .05).clip(0, 1)
def tkk(vel=1.0, f=2500, seed=2): n = int(.07 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 190) + .6 * np.sin(2 * np.pi * f * .43 * t) * np.exp(-t * 120) + .5 * filt(np.random.default_rng(seed).standard_normal(n), 1500, 7000) * np.exp(-t * 260))
def clack(vel=1.0, seed=3): r = np.random.default_rng(seed); n = int(.32 * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((410, 1, 38), (980, .7, 44), (1730, .5, 52), (3120, .3, 60))) + .8 * filt(r.standard_normal(n), 400, 5000) * np.exp(-t * 90))
def ratch(t0, t1, n, vol, pan=0.0, f0=1900, f1=2700): [fx.add(tkk(1.0, f0 + (f1 - f0) * k / n, k), t0 + (t1 - t0) * k / n, vol * (.8 + .4 * hsh(k, 5)), pan) for k in range(n)]
def ding(vel=1.0, f=2093, d=1.1): n = int(d * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 4.5) + .45 * np.sin(2 * np.pi * f * 2.74 * t) * np.exp(-t * 8) + .2 * np.sin(2 * np.pi * f * 5.3 * t) * np.exp(-t * 16)) * np.minimum(1, (d - t) / .1).clip(0, 1)
def horn2(d=.3, f=330, vel=1.0, seed=4):   # a 1930s car horn: two reeds, nasal and a little sour
    n = int(d * SR); t = tt(n); x = sum((2 * ((q * t + .13 * k) % 1) - 1) for k, q in enumerate((f, f * 1.262))) + .1 * filt(np.random.default_rng(seed).standard_normal(n), 400, 3000); return vel * norm(filt(np.tanh(x * 1.6), 320, 2300, 2)) * seg(n, .012, .05)
def ahooga(vel=1.0): n = int(.62 * SR); t = tt(n); f = np.interp(t, [0, .10, .26, .32, .62], [240, 520, 540, 380, 250]); x = 2 * ((np.cumsum(f) / SR) % 1) - 1; return vel * norm(filt(np.tanh(2 * x), 380, 2400, 2) * (1 + .35 * np.sin(2 * np.pi * 46 * t))) * seg(n, .02, .10)
def motor(d, f0=24, f1=24, vel=1.0, seed=8):   # an old four-cylinder engine: soft puffs, a valve tick, a low hum
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); ph = np.cumsum(np.linspace(f0, f1, n)) / SR; p = np.exp(-(ph % 1) * 7); return vel * norm(filt(r.standard_normal(n), 60, 900) * p + .30 * filt(r.standard_normal(n), 1400, 4200) * np.exp(-((ph * .5) % 1) * 26) + .5 * np.sin(2 * np.pi * ph * 2) * .4)
def tbell(vel=1.0): n = int(.9 * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((1180, 1, 5), (1790, .6, 7), (2950, .5, 9), (4180, .25, 13))))
def passby(d=1.8, vel=1.0, seed=12): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); e = np.exp(-((t - d / 2) / (d * .2)) ** 2); return vel * norm((filt(r.standard_normal(n), 60, 900) + .4 * filt(r.standard_normal(n), 900, 4000) * e) * e + .5 * motor(d, 40, 30, 1.0, seed) * e)
def traffic(d, vel=1.0, seed=11): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 45, 380) * (.6 + .4 * np.sin(2 * np.pi * .31 * t + seed)) + .25 * filt(r.standard_normal(n), 380, 1600) * (.5 + .5 * np.sin(2 * np.pi * .43 * t)) + .5 * motor(d, 21, 23, 1.0, seed) + .4 * motor(d, 28, 26, 1.0, seed + 1))
def squeal(d=.4, vel=1.0): n = int(d * SR); t = tt(n); f = np.interp(t, [0, d], [980, 820]) * (1 + .012 * np.sin(2 * np.pi * 34 * t)); return vel * norm(filt(np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)), 600, 3800) + .4 * filt(np.random.default_rng(5).standard_normal(n), 900, 4000)) * seg(n, .06, .16)
def scribble(d, vel=1.0, seed=9): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 1700, 6500) * (.55 + .45 * np.abs(np.sin(2 * np.pi * 9 * t + seed)))) * seg(n, .015, .03)
def popx(vel=1.0, f=520): n = int(.13 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * t / .13)) / SR) * np.exp(-t * 26)) * np.minimum(1, t / .003)
def beepx(f=1318, d=.09, vel=1.0): n = int(d * SR); t = tt(n); return vel * np.sin(2 * np.pi * f * t) * seg(n, .004, .02)
walla = lambda d, seed: fade(murmur(d, 1.0, seed, 9), .15, .25)
grum = lambda d, seed: fade(low(murmur(d, 1.0, seed, 14), 1500), .12, .2)
walkn = lambda t0, t1, seed, vol=.026, dt=.44: [fx.add(low(boot(1.0, seed + j), 2100), t0 + .08 + dt * j, vol * (.8 + .4 * hsh(j, seed)), .06 * (-1) ** j) for j in range(int((t1 - t0 - .05) / dt))]
# 1. your nickel goes in
fx.add(fade(traffic(3.4, 1.0, 11), .05, .15), 0, .040, -.3); fx.add(walla(3.3, 30), 0, .010, .4); [fx.add(tkk(1.0, 2500 if j % 2 else 2100, j), .10 + .25 * j, .020, .1) for j in range(5)]; fx.add(silk(.5, 1.0, 61), .15, .020, .3); fx.add(scrape(.12, 1.0, 4), 1.22, .020, .1); fx.add(coin(1.0, 1), 1.34, .150, .08); fx.add(low(silk(.3, 1.0, 62), 3000), 1.6, .014, .2)
fx.add(creak(.22, 1.0, 420, 21), 1.84, .016, .1); ratch(1.86, 2.16, 7, .046, .1, 1500, 2100); fx.add(clack(1.0, 3), 2.14, .100, 0); ratch(2.18, 2.90, 15, .024, 0); fx.add(ding(1.0, 2349), 2.92, .040, 0); fx.add(horn2(.16, 392), .62, .010, -.6); fx.add(passby(1.9, 1.0, 12), .5, .026, -.4)
# 2. along the pavement
fx.add(fade(traffic(4.1, 1.0, 13), .1, .15), 3.33, .034, -.4); walkn(3.37, 7.4, 60); fx.add(walla(4.0, 31), 3.36, .008, .5); fx.add(passby(1.8, 1.0, 14), 4.6, .026, -.5); fx.add(horn2(.14, 349), 5.62, .007, -.7); fx.add(tbell(1.0), 6.72, .008, -.6); [fx.add(lark(1.0, .8, s), a, .004, q) for s, a, q in ((3, 4.2, .5), (5, 6.6, .4))]
# 3. the keys
fx.add(jingle(1.0, 3), 7.72, .034, -.2); fx.add(jingle(1.0, 4), 8.55, .046, 0); fx.add(jingle(1.0, 5), 9.30, .040, .1); fx.add(walla(2.8, 32), 7.42, .008, .3); fx.add(shaped(claps(1.2, 1.0, 5, 40), [(0, 0), (.3, 1), (1.2, .2)]), 8.95, .012, .4); [fx.add(soft(1.0, 40 + j), 7.75 + .60 * j, .012, .35) for j in range(4)]; fx.add(low(fade(traffic(2.8, 1.0, 15), .1, .15), 380), 7.42, .014)
# 4. the jam
fx.add(fade(traffic(4.1, 1.0, 17), .05, .15), 10.2, .056); [fx.add(horn2(d, f, 1.0, j), a, v, p) for j, (a, d, f, v, p) in enumerate(((10.30, .30, 330, .030, -.5), (10.52, .14, 392, .026, .5), (10.70, .24, 392, .026, .5), (11.16, .36, 277, .030, -.2), (11.62, .16, 440, .026, .7), (11.84, .28, 440, .026, .7), (12.30, .20, 311, .018, -.6), (13.02, .26, 349, .018, -.7)))]; fx.add(ahooga(1.0), 11.30, .026, .3)
fx.add(tbell(1.0), 10.86, .026, .05); fx.add(tbell(1.0), 11.08, .026, .05); fx.add(grum(1.9, 33), 10.25, .014, .3)
# 5. behind the wheel
fx.add(fade(motor(2.0, 26, 15, 1.0, 21), .05, .1), 12.24, .046, 0); fx.add(squeal(.42), 12.98, .016, .3); fx.add(passby(1.5, 1.0, 19), 12.1, .022, .2); fx.add(creak(.3, 1.0, 190, 23), 12.6, .010, -.2); fx.add(low(slam(1.0, 6), 900), 13.78, .050, .1); fx.add(rattle(.25, 1.0, 3), 13.80, .012, .1)
# 6. one floor up
fx.add(low(fade(traffic(4.2, 1.0, 23), .1, .15), 420), 14.24, .028); [fx.add(low(horn2(d, f, 1.0, 9), 900), a, .012, p) for a, d, f, p in ((14.42, .24, 330, -.3), (15.02, .18, 392, .3), (16.02, .3, 294, -.1))]; [fx.add(tkk(1.0, 1500 if j % 2 else 1250, 20 + j), 14.44 + .5 * j, .014, .4) for j in range(8)]; fx.add(low(wind(4.2, 1.0, 30, 160), 380), 14.24, .008); [fx.add(tap(1.0), a, .008, .6) for a in (14.5, 14.62, 14.78, 14.9, 15.1, 15.2, 15.36)]; fx.add(soft(1.0, 45), 15.25, .018, -.1); fx.add(soft(1.0, 46), 15.6, .018, -.1)
# 7. a coin, a clock, a meter
[fx.add(scribble(1.72 * (b - a) + .02, 1.0, k), 16.56 + 1.72 * a, .040, -.1 + .05 * k) for k, (a, b) in enumerate(((0, .21), (.28, .36), (.41, .46), (.5, .55), (.6, .78), (.82, .86), (.9, 1.0)))]; [fx.add(tkk(1.0, 3300, 30 + j), 16.6 + .25 * j, .010, .1) for j in range(7)]; fx.add(paper(1.0, .2), 18.28, .014)
# 8. the workshop
[fx.add(tkk(1.0, 1300 + 260 * (j % 3), 40 + j), 18.72 + .125 * j, .020 * (.7 + .5 * hsh(j, 4)), .15) for j in range(20)]; fx.add(fade(low(wheels(2.8, 1.0, 6), 700), .1, .1), 18.48, .024, -.3); fx.add(shaped(low(buzz(2.8, 1.0), 260), [(0, .4), (2.8, .4)]), 18.48, .006); fx.add(clink(1.0, 5), 19.25, .016, -.5); fx.add(clink(1.0, 6), 20.30, .012, .6); fx.add(creak(.3, 1.0, 260, 24), 19.8, .010, .3); fx.add(scribble(.3, 1.0, 8), 20.55, .010, -.4)
# 9. the lid goes on
[fx.add(tkk(1.0, 2300 if j % 2 else 1900, 60 + j), 21.32 + .12 * j, .036, 0) for j in range(5)]; fx.add(shaped(whoosh(.45, 1.0), [(0, .1), (.38, 1), (.45, .2)]), 21.48, .026, .3); fx.add(clack(1.0, 7), 21.915, .150, 0); fx.add(low(thud(1.0, 23, 120), 700), 21.915, .080); fx.add(ding(1.0, 2349), 22.04, .036, 0); [fx.add(tkk(1.0, 2300 if j % 2 else 1900, 70 + j), 22.18 + .12 * j, .014, 0) for j in range(5)]
# 10. extra, extra
fx.add(fade(traffic(5.4, 1.0, 25), .1, .15), 22.82, .034, -.3); fx.add(flap(.4, 1.0, 20), 22.90, .020, .05); fx.add(paper(1.0, .3), 23.02, .036, .05); [fx.add(paper(1.0, .14), 23.6 + .72 * j, .010, .05) for j in range(3)]; fx.add(walla(5.3, 34), 22.86, .010, .4); fx.add(tbell(1.0), 24.40, .010, -.6); fx.add(passby(1.6, 1.0, 16), 23.6, .022, -.5); [fx.add(soft(1.0, 47 + j), 22.98 + .628 * j, .010, 0) for j in range(4)]
# 11. the first meter
fx.add(creak(.7, 1.0, 330, 26), 25.62, .012, 0); fx.add(clack(1.0, 9), 26.50, .120, 0); fx.add(low(thud(1.0, 26, 110), 600), 26.50, .070); [ratch(a, a + .30, 6, .030, -.2, 1100, 1300) for a in (25.56, 26.70, 27.27, 27.84)]; fx.add(shaped(claps(1.7, 1.0, 7, 55), [(0, 0), (.3, 1), (1.3, .8), (1.7, 0)]), 26.58, .024, .3)
# 12. a driver pays
fx.add(fade(traffic(4.3, 1.0, 27), .1, .15), 28.22, .032, -.3); fx.add(jingle(1.0, 8), 28.34, .016, .2); fx.add(silk(.4, 1.0, 64), 28.5, .014, .2); fx.add(coin(1.0, 2), 29.38, .140, -.05); fx.add(creak(.2, 1.0, 420, 27), 29.56, .014, -.05); ratch(29.56, 29.90, 7, .044, -.05, 1500, 2100); fx.add(clack(1.0, 4), 29.86, .080, -.05); ratch(29.92, 30.34, 10, .022, -.05); fx.add(passby(1.5, 1.0, 18), 28.6, .020, -.6)
# 13. the hour runs down
[fx.add(tkk(1.0, 2400 if j % 2 else 2000, 80 + j), 30.50 + 1.25 * (j / 13), .044, 0) for j in range(13)]; [fx.add(low(boot(1.0, 90 + j), 1700), 30.58 + .34 * j, .030, -.4 + .12 * j) for j in range(3)]; fx.add(clack(1.0, 5), 31.77, .160, 0); fx.add(low(popx(1.0, 190), 900), 31.77, .060); fx.add(scribble(.55, 1.0, 6), 31.86, .018, -.2)
# 14. uproar
[fx.add(grum(2.1, s), 32.38, g, p) for s, g, p in ((35, .036, -.4), (36, .036, .4), (37, .030, 0))]; [fx.add(soft(1.0, 50 + j), 32.6 + .33 * j, .014, -.3 + .1 * j) for j in range(6)]; fx.add(horn2(.2, 330), 33.62, .009, -.7)
# 15. a rubber of bridge
fx.add(fade(low(traffic(3.3, 1.0, 29), 700), .1, .15), 34.5, .014, -.4); [(fx.add(tap(1.0), a, .036, -.1), fx.add(paper(1.0, .1), a - .06, .020, -.1)) for a in (35.22, 35.97, 36.72, 37.47)]; fx.add(flap(.5, 1.0, 34), 34.56, .022, -.1); fx.add(walla(3.2, 38), 34.5, .009, .5); [fx.add(lark(1.0, .8, s), a, .007, q) for s, a, q in ((3, 34.8, -.5), (5, 36.3, .6), (4, 37.2, -.3))]; fx.add(creak(.2, 1.0, 280, 28), 36.1, .010, -.3); [fx.add(tkk(1.0, 2200, 95 + j), 34.7 + .4125 * j, .008, .3) for j in range(7)]
# 16. from Oklahoma City outwards
fx.add(clack(1.0, 6), 37.86, .060); [(fx.add(popx(1.0, 300 * 2 ** (j / 13)), 38.08 + 1.93 * (j / 26) ** .85, .017, .7 * np.sin(j * 2.4)), fx.add(tkk(1.0, 1500 + 60 * j, j), 38.09 + 1.93 * (j / 26) ** .85, .016, .7 * np.sin(j * 2.4))) for j in range(27)]; fx.add(shaped(whoosh(2.0, 1.0), [(0, .1), (1.6, 1), (2.0, .1)]), 38.0, .016)
# 17. twenty years a step
[(fx.add(clack(1.0, 10 + k), a, .070), fx.add(shaped(whoosh(.4, 1.0), [(0, .2), (.26, 1), (.4, .1)]), a - .26, .030)) for k, a in enumerate((40.84, 42.20, 43.50))]; walkn(40.86, 44.95, 70, .024); fx.add(fade(traffic(4.1, 1.0, 31), .1, .15), 40.84, .030, -.4); fx.add(passby(1.4, 1.0, 20), 40.9, .022, -.5); fx.add(passby(1.3, 1.0, 21), 42.25, .024, -.5); fx.add(fade(low(wind(1.5, 1.0, 33, 300), 900), .1, .2), 43.5, .010); [fx.add(beepx(f), a, .014, -.4) for a, f in ((43.86, 1318), (43.98, 1760))]
# 18. to pay
fx.add(fade(traffic(1.75, 1.0, 33), .1, .1), 44.96, .026, -.3); fx.add(clink(1.0, 8), 45.48, .034, .2); fx.add(ding(1.0, 3136, .8), 45.50, .014, .2); [fx.add(tkk(1.0, 2300 if j % 2 else 1900, j), 45.10 + .43 * j, .014, -.4) for j in range(4)]
# 19. or to go round and round
fx.add(shaped(whoosh(.4, 1.0), [(0, .2), (.26, 1), (.4, .1)]), 46.48, .030); fx.add(fade(motor(1.9, 34, 40, 1.0, 35), .05, .1), 46.70, .036, 0); fx.add(low(fade(traffic(1.9, 1.0, 36), .1, .1), 600), 46.70, .022); fx.add(squeal(.24), 47.30, .010, .5); fx.add(squeal(.22), 48.20, .010, -.3); fx.add(horn2(.12, 392), 47.62, .010, -.4)
# 20. there it goes again
fx.add(fade(low(traffic(3.8, 1.0, 37), 700), .2, .5), 48.5, .016); [fx.add(passby(1.9, 1.0, s), a - .95, .080, -.35) for a, s in ((48.80, 41), (50.96, 42))]; [fx.add(horn2(.13, 392), a, .022, -.4) for a in (51.16, 51.36)]; [fx.add(tkk(1.0, 2300 if j % 2 else 1900, j), 49.75 + .5 * j, .020, .2) for j in range(5)]; [fx.add(lark(1.0, .8, s), a, .006, q) for s, a, q in ((3, 49.6, .5), (5, 50.5, -.5))]; fx.add(silk(.4, 1.0, 66), 50.2, .010, .3)
'''
LIB = open('muslib.txt').read()
MUS = LIB + r'''
def ub(f, d=.5, v=.4):   # an upright bass, plucked: a round low note with a little finger on it
    n = int((d + .12) * SR); t = tt(n); x = np.sin(2 * np.pi * f * t) + .55 * np.sin(4 * np.pi * f * t) * np.exp(-t * 5) + .28 * np.sin(6 * np.pi * f * t) * np.exp(-t * 8) + .12 * np.sin(8 * np.pi * f * t) * np.exp(-t * 12) + .25 * filt(np.random.default_rng(4).standard_normal(n), 300, 2200) * np.exp(-t * 110)
    return v * norm(x) * np.minimum(1, t / .004) * np.exp(-t * 2.8) * np.clip((d + .12 - t) / .12, 0, 1)
def bj(ch, v=.2, d=.20):   # one chop of a tenor banjo
    n = int(d * SR); x = np.zeros(n + 900)
    for k, q in enumerate(ch): p = pluck(hz(q), d, .85, .988); i = int(.006 * k * SR); m = min(len(p), len(x) - i); x[i:i + m] += p[:m]
    x = x[:n]; return v * norm(filt(x, 260, 5200, 2)) * np.exp(-tt(n) * 9) * seg(n, .001, .03)
def mt(f, d, v=.25):   # a trumpet in a tight mute
    n = int((d + .07) * SR); t = tt(n); x = brass([f], d + .07, 1.0, .02, .07, 5200)[:n]; x = np.pad(x, (0, n - len(x))); return v * norm(filt(x, 850, 3000, 2) + .22 * filt(x, 200, 900, 2)) * (1 + .10 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - .12) / .15, 0, 1))
def brush(v=.1): return brushes(v, .16)
UP = lambda q, s: hz(q) * 2 ** (s / 12)
def fids(seq, t0, bt, v=.20, th=None, pan=.22):   # two fiddles; th = semitones for the second one, note by note (or one number)
    for k, (q, s, d) in enumerate(seq): put(fiddle(hz(q), d * bt * .96, v), t0 + s * bt, 1.0, pan); (th is not None) and put(fiddle(UP(q, th[k] if hasattr(th, '__len__') else th), d * bt * .96, v * .7), t0 + s * bt + .006, 1.0, -pan)
CH = {'G': ('G2', 'D2', ['B3', 'D4', 'G4']), 'Em': ('E2', 'B1', ['B3', 'E4', 'G4']), 'C7': ('C2', 'G2', ['A#3', 'E4', 'G4']), 'D7': ('D2', 'A2', ['C4', 'F#4', 'A4']), 'A7': ('A2', 'E2', ['C#4', 'G4', 'A4']), 'E7': ('E2', 'B1', ['B3', 'D4', 'G#4']), 'Am': ('A2', 'E2', ['C4', 'E4', 'A4']), 'B7': ('B1', 'F#2', ['A3', 'D#4', 'F#4']), 'Cm': ('C2', 'G2', ['C4', 'D#4', 'G4']), 'Eb': ('D#2', 'A#1', ['A#3', 'D#4', 'G4']), 'C': ('C2', 'G2', ['C4', 'E4', 'G4'])}
def band(chs, t0, bt, v=1.0, br_=1.0, walk=False, chop=1.0):   # two beats to a chord: bass on one, banjo and brush on two, a swung tap between
    for j, c in enumerate(chs):
        a, f, ch = CH[c]; t = t0 + 2 * j * bt; put(ub(hz(a), bt * .9, .42 * v), t); put(ub(hz(f), bt * .9, .34 * v), t + bt) if walk else None; put(bj(ch, .20 * v * chop), t + bt, 1.0, .35); put(bj(ch, .10 * v * chop), t + 1.67 * bt, 1.0, .35); put(brush(.10 * br_), t + bt, 1.0, -.2); put(brush(.05 * br_), t + .67 * bt, 1.0, -.2); put(brush(.05 * br_), t + 1.67 * bt, 1.0, -.2); put(hat(.030 * br_), t, 1.0, -.3)
# ---- the tune, in G (four beats each, swung)
T1 = [('D4', 0, .55), ('G4', .67, .30), ('B4', 1, .85), ('A4', 2, .60), ('G4', 2.67, .30), ('E4', 3, .85)]
T2 = [('D4', 0, .55), ('G4', .67, .30), ('A#4', 1, .55), ('B4', 1.67, .30), ('D5', 2, 1.10), ('B4', 3.33, .55)]
T3 = [('E5', 0, .55), ('D5', .67, .30), ('C5', 1, .85), ('A4', 2, .55), ('B4', 2.67, .30), ('C5', 3, .30), ('C#5', 3.67, .30)]
T4 = [('D5', 0, .55), ('B4', .67, .30), ('A4', 1, .55), ('F#4', 1.67, .30), ('G4', 2, 1.3)]
ST = [('D4', 0, .5), ('G4', .5, .5), ('B4', 1, .9), ('A4', 2, .5), ('G4', 2.5, .5), ('E4', 3, .9)]   # the same, with straight eighths
plus = lambda seq, k: [(a, b + k, d) for a, b, d in seq]
ticks = lambda t0, n, dt, v=.06: [put(woodblock(v * (1.0 if j % 2 == 0 else .75), 1500 if j % 2 == 0 else 1150), t0 + j * dt, 1.0, -.35) for j in range(n)]
# 1. tick, tock, clink
ticks(.10, 13, .25, .055); [put(ub(hz(x), .22, .40), .10 + .5 * j) for j, x in enumerate(['G1', 'D2', 'G1', 'B1'])]; pz([('G3', .5, .3), ('B3', 1.5, .3)], .10, .34, .5); put(rev_cymbal(.7, .20), .72)
put(celesta(hz('D6'), 1.2, .20), 1.40, 1.0, .1); put(celesta(hz('G6'), 1.4, .18), 1.50, 1.0, .1); [put(mar(hz(x), .22), 2.18 + .09 * j, 1.0, -.3 + .08 * j) for j, x in enumerate(['G4', 'A4', 'B4', 'D5', 'E5', 'G5', 'A5', 'B5'])]; put(ub(hz('D2'), .3, .42), 2.18); put(ub(hz('D2'), .3, .42), 2.68); fids([('A3', 0, .30), ('B3', .33, .30), ('C4', .67, .28), ('C#4', 1.0, .30)], 2.88, .44, .20); put(tabor(.16, True, 3), 3.10)
# 2. the band strikes up
q = 4.07 / 8; band(['G', 'Em', 'C7', 'G'], 3.35, q, 1.0, 1.0, True); fids(T1 + plus(T2, 4), 3.35, q, .24, [4, 5, 4, 3, 5, 3, 4, 5, 6, 5, -5, -4]); [put(clar(hz(x), .22, .16), 3.35 + s * q, 1.0, -.25) for x, s in (('G5', 1.67), ('F#5', 2.0), ('E5', 5.67), ('D5', 6.0), ('D5', 7.0), ('F#5', 7.33), ('A5', 7.67))]; put(cymbal(.24, 1.4), 3.35, 1.0, .2)
# 3. a new car in the family
q = 2.8 / 6; band(['C', 'Am', 'D7'], 7.42, q, .9, .9, True); tune(mt, T3[:3] + [('E5', 1.67, .28), ('G5', 2, .8), ('E5', 3, .55), ('C5', 3.67, .3), ('D5', 4, .55), ('F#5', 4.67, .3), ('A5', 5, .8)], 7.42, .26, q, -.15); put(celesta(hz('G6'), 1.0, .16), 8.56, 1.0, .2); put(celesta(hz('C7'), 1.0, .14), 8.66, 1.0, .2); hrp(['D5', 'F#5', 'A5', 'C6'], 9.75, .06, .14)
# 4. bumper to bumper: the band gets stuck
q = 4.02 / 8; [(put(ub(hz(a), q * .8, .44), 10.22 + j * q), put(bj(c, .20), 10.22 + (j + .5) * q, 1.0, .35)) for j, (a, c) in enumerate((('E2', ['B3', 'E4', 'G4']), ('D#2', ['B3', 'D#4', 'G4']), ('D2', ['B3', 'D4', 'G4']), ('C#2', ['A#3', 'E4', 'G4']), ('C2', ['C4', 'E4', 'A4']), ('B1', ['B3', 'D#4', 'A4']), ('A#1', ['A#3', 'D4', 'E4']), ('B1', ['A3', 'D#4', 'F#4'])))]
br([('E3', 0, .4), ('E3', .5, .4), ('F3', 1, .9), ('E3', 2, .4), ('E3', 2.5, .4), ('D#3', 3, .9)], 10.22, q, .32, -.2); tune(bassoon, [('E3', 4, .45), ('G3', 4.5, .45), ('F#3', 5, .45), ('F3', 5.5, .45), ('E3', 6, .9)], 10.22, .32, q, -.15); [put(snap(.10), 10.22 + (j + .5) * q, 1.0, .1) for j in range(8)]; wah('D#4', 'B3', 13.62, .46, .26); put(rev_cymbal(.5, .16), 11.74)
# 5. a man at a window
q = 2.26 / 4; put(pad(['C3', 'G3', 'B3'], 2.1, .8, .4, .4), 14.24, .20); [put(vibe(hz(x), 1.6, .16), 14.24 + s * q, 1.0, p) for x, s, p in (('E5', 0, -.2), ('D5', .67, .1), ('B4', 1, .2), ('G4', 2, -.1), ('A4', 2.67, .1), ('B4', 3, .2))]; tune(clar, [('G4', 1.2, .7), ('F#4', 2, .6), ('E4', 2.67, 1.1)], 14.24, .20, q, .25); put(ub(hz('C2'), 1.0, .36), 14.24); put(ub(hz('A1'), .9, .34), 14.24 + 2 * q); ticks(14.44, 8, .25, .030)
# 6. a coin plus a clock
q = 1.96 / 4; [put(pizz(hz(x), vel=.34), 16.5 + .5 * q * j, 1.0, .2 * (-1) ** j) for j, x in enumerate(['D3', 'F#3', 'A3', 'C4', 'D4', 'F#4', 'A4', 'C5'])]; ticks(16.5, 8, q / 2, .045); [put(celesta(hz(x), 1.0, .20), a, 1.0, .1) for x, a in (('D5', 16.56), ('F#5', 17.04), ('A5', 17.28), ('C6', 17.60), ('D6', 17.98))]; hrp(['D5', 'F#5', 'A5', 'C6', 'D6', 'F#6'], 18.08, .05, .17); put(ub(hz('D2'), .5, .36), 16.5); put(ub(hz('D2'), .5, .36), 16.5 + 2 * q)
# 7. clockwork
q = 2.84 / 6; ost_ = ['G3', 'D4', 'B3', 'D4']; [put(pizz(hz((['G3', 'D4', 'B3', 'D4'], ['A3', 'E4', 'C4', 'E4'], ['A3', 'D4', 'C4', 'F#4'])[j // 8][j % 4]), vel=.26), 18.46 + .25 * q * j, 1.0, .3 * (-1) ** j) for j in range(24)]; ticks(18.46, 12, q / 2, .050); [put(ub(hz(x), q * .9, .40), 18.46 + k * q) for k, x in enumerate(['G1', 'D2', 'A1', 'E2', 'D2', 'A1'])]; tune(bassoon, tr(T1, -1) + [('F#3', 4, .55), ('A3', 4.67, .3), ('C4', 5, .9)], 18.46, .30, q, -.15); st(['G2', 'D3', 'B3'], 18.5, 2.6, .14, .8, .2, 1500)
# 8. ta-da: Park-O-Meter
put(rev_cymbal(.55, .30), 21.38); [put(tabor(.05 + .012 * j, True, j), 21.42 + .06 * j, 1.0, .1) for j in range(8)]; put(brass(['G3', 'D4', 'G4', 'B4'], .80, .40, .012, .10, 3600), 21.93, 1.0, -.1); put(cymbal(.40, 1.8), 21.93, 1.0, .2); put(timp(hz('G2'), .6), 21.93); put(ub(hz('G1'), .8, .46), 21.93); st(['G2', 'D3', 'B3', 'G4'], 21.93, .80, .28, .03, .1, 2400); hrp(['G4', 'B4', 'D5', 'G5', 'B5', 'D6'], 21.97, .05, .19); put(celesta(hz('G6'), 1.2, .16), 22.28, 1.0, .1)
# 9. opening day: the whole band
q = 5.40 / 12; band(['G', 'Em', 'C7', 'G', 'Am', 'D7'], 22.84, q, 1.05, 1.1, True); fids(T1 + plus(T2, 4), 22.84, q, .22, [4, 5, 4, 3, 5, 3, 4, 5, 6, 5, -5, -4]); tune(mt, plus(T1, 0)[2:5] + plus(T3, 8)[:7], 22.84, .24, q, -.25); tune(clar, [('G5', 1.67, .3), ('F#5', 2, .4), ('E5', 2.67, .3), ('D5', 5.67, .3), ('G5', 6, .8), ('A5', 8, .8), ('C6', 9, .8), ('A5', 10, .5), ('F#5', 10.67, .3), ('D5', 11, .8)], 22.84, .18, q, .3); put(cymbal(.30, 1.6), 22.84, 1.0, .2); [put(tabor(.05 + .010 * j, True, j), 26.06 + .055 * j, 1.0, .15) for j in range(8)]; put(cymbal(.30, 1.4), 26.50, 1.0, .2); put(timp(hz('D2') * 2, .4), 26.50)
# 10. five cents, sixty minutes
ticks(28.24, 9, .25, .055); pz([('G2', 0, .8), ('D3', 1, .4), ('B2', 2, .8), ('D3', 3, .4)], 28.26, .44, .5); put(vibe(hz('B4'), 1.4, .15), 28.30, 1.0, -.2); put(vibe(hz('D5'), 1.2, .14), 28.80, 1.0, .2); put(celesta(hz('D6'), 1.2, .20), 29.44, 1.0, .0); put(celesta(hz('G6'), 1.4, .18), 29.54, 1.0, .0); [put(mar(hz(x), .20), 29.92 + .07 * j, 1.0, -.2 + .07 * j) for j, x in enumerate(['G4', 'B4', 'D5', 'G5', 'B5'])]
[put(pizz(hz(x), vel=.34), 30.50 + 1.25 * j / 12, 1.0, .15 * (-1) ** j) for j, x in enumerate(['G4', 'F#4', 'F4', 'E4', 'D#4', 'D4', 'C#4', 'C4', 'B3', 'A#3', 'A3', 'G#3'])]; put(tremolo(['G3', 'A#3', 'C#4', 'E4'], 1.25, .18, 12, 1700, .7, .05), 30.50); wah('D4', 'C#4', 31.78, .26, .32); wah('C4', 'B3', 32.08, .32, .30); put(ub(hz('E1'), .5, .46), 31.78); put(snap(.16), 31.78)
# 11. an outrage
q = 2.08 / 4; [(put(ub(hz(a), .3, .48), 32.42 + j * q), put(kick(.34), 32.42 + j * q), put(tom(.22, 110, .3), 32.42 + (j + .5) * q)) for j, a in enumerate(['E2', 'E2', 'C2', 'B1'])]; br([('E3', 0, .4), ('G3', .5, .4), ('B3', 1, .4), ('A#3', 1.5, .4), ('A3', 2, .4), ('G3', 2.5, .4), ('F#3', 3, .9)], 32.42, q, .36, -.2); st(['E3', 'B3', 'G4'], 32.42, .9, .22, .05, .1, 1900); st(['C3', 'A3', 'F#4'], 33.46, .5, .22, .05, .1, 1900); st(['B2', 'A3', 'D#4'], 33.98, .46, .24, .05, .1, 2000)
# 12. four players and a nickel: a lazy rag
q = 3.3 / 8; band(['G', 'E7', 'A7', 'D7'], 34.5, q, .72, .8, True, .9); tune(clar, [('B4', 0, .30), ('C5', .33, .3), ('C#5', .67, .3), ('D5', 1, 1.0), ('B4', 2, .55), ('G#4', 2.67, .3), ('E4', 3, .8), ('G4', 4, .55), ('E4', 4.67, .3), ('C#5', 5, .55), ('A4', 5.67, .3), ('F#4', 6, .55), ('A4', 6.67, .3), ('C5', 7, .8)], 34.5, .26, q, -.1)
# 13. coast to coast
q = 3.04 / 8; band(['C', 'E7', 'Am', 'D7'], 37.8, q, 1.0, 1.1, True); [put(mar(hz(x), .18 + .006 * j), 38.08 + .125 * j, 1.0, .5 * np.sin(j * 1.7)) for j, x in enumerate(['G4', 'C5', 'E5', 'G5', 'G#4', 'B4', 'D5', 'E5', 'A4', 'C5', 'E5', 'A5', 'C5', 'D5', 'F#5', 'A5', 'C6', 'D6'])]; st(['C3', 'G3', 'E4'], 37.8, .74, .20, .3, .1, 1500); st(['E3', 'G#3', 'D4'], 38.56, .74, .23, .1, .1, 1700); st(['A2', 'E3', 'C4', 'A4'], 39.32, .74, .26, .1, .1, 1900); st(['D3', 'A3', 'C4', 'F#4'], 40.08, .70, .30, .1, .06, 2300); fids(T3 + [('D5', 4, .55), ('E5', 4.67, .3), ('F#5', 5, .55), ('G5', 5.67, .3), ('A5', 6, 1.6)], 37.8, q, .20, -4); put(riser(1.1, .4, 300, 6000), 39.70, .16); [put(tabor(.05 + .010 * j, True, j), 40.10 + .061 * j, 1.0, .15) for j in range(12)]
# 14a. 1955: triplets on the piano and a honking low reed
q = 1.36 / 4; [[put(piano(hz(x), .30, .5), 40.84 + q * j / 3 * 1.0, .22, .3) for x in (['B3', 'D4', 'G4'] if j < 6 else ['B3', 'E4', 'G4'])] for j in range(12)]; bs([(0, 'G2'), (1, 'B2'), (2, 'E2'), (3, 'G2')], 40.84, q, .42, .3); [put(snap(.18), 40.84 + q * j, 1.0, .05) for j in (1, 3)]; put(kick(.42), 40.84); put(kick(.36), 40.84 + 2 * q); tune(lambda f, d, v: brass([f], d, v, .02, .06, 2200, .006), T1, 40.84, .28, q, -.1); put(cymbal(.22, 1.0), 40.84, 1.0, .2)
# 14b. 1985: machines
q = 1.30 / 4; put(pad(['C3', 'G3', 'E4', 'B4'], 1.30, 1.0, .05, .1), 42.20, .26); [put(syn(hz('C2') if j < 4 else hz('D2'), .15, .40, 1300), 42.20 + q * j / 2) for j in range(8)]; [put(kick(.46), 42.20 + q * j) for j in (0, 2)]; [put(np.pad(snap(.34), (0, 4000)) + .16 * norm(filt(np.random.default_rng(6).standard_normal(len(snap(.34)) + 4000), 500, 7000)) * np.linspace(1, .55, len(snap(.34)) + 4000), 42.20 + q * j) for j in (1, 3)]; [put(hat(.05), 42.20 + q * j / 2, 1.0, .3) for j in range(8)]; tune(lambda f, d, v: chip(f, d + .05, v) + .5 * chip(f * 1.006, d + .05, v), [('D5', 0, .5), ('G5', .5, .3), ('A#4', 1, .5), ('B4', 1.5, .45), ('D5', 2, 1.0), ('B4', 3.25, .6)], 42.20, .26, q, .1)
# 14c. today: small and clean
q = 1.48 / 4; [put(vibe(hz(x), 1.2, .11), 43.50 + .012 * k, 1.0, -.2 + .13 * k) for k, x in enumerate(['C4', 'E4', 'G4', 'B4'])]; [put(vibe(hz(x), 1.0, .11), 43.50 + 2 * q + .012 * k, 1.0, -.2 + .13 * k) for k, x in enumerate(['D4', 'F#4', 'A4', 'C5'])]; [put(kick(.44), 43.50 + q * j) for j in (0, 1.5, 2.5)]; [put(snap(.14), 43.50 + q * j, 1.0, .1) for j in (1, 3)]; [put(hat(.035), 43.50 + q * j / 4, 1.0, .3) for j in range(16)]; put(syn(hz('C2'), .40, .42, 500), 43.50); put(syn(hz('D2'), .40, .42, 500), 43.50 + 2 * q); tune(wood, [('E5', 0, .5), ('D5', .5, .5), ('C5', 1, .5), ('A4', 1.5, .5), ('B4', 2, .5), ('C5', 2.5, .5), ('D5', 3, .9)], 43.50, .24, q, .1)
# 15. would you rather
q = .43; ticks(44.98, 8, q / 2, .045); put(ub(hz('G1'), .6, .42), 44.98); put(ub(hz('D2'), .5, .36), 44.98 + 2 * q); tune(clar, T1, 44.98, .24, q, .1); [put(pizz(hz(x), vel=.26), 44.98 + s * q, 1.0, -.2) for x, s in (('B3', 1), ('D4', 1.67), ('B3', 3), ('E4', 3.67))]
# 16. round, and round, and round
q = 1.85 / 8; [put(pizz(hz(x), vel=.30), 46.70 + .5 * q * j, 1.0, .5 * np.sin(j * .785)) for j, x in enumerate(['G3', 'B3', 'D4', 'B3', 'E3', 'G#3', 'B3', 'D4', 'A3', 'C#4', 'E4', 'C#4', 'D3', 'F#3', 'A3', 'C4'])]; [put(ub(hz(x), .3, .40), 46.70 + 2 * q * j) for j, x in enumerate(['G1', 'E2', 'A1', 'D2'])]; tune(bassoon, [('B3', 0, .9), ('D4', 1, .9), ('G#3', 2, .9), ('B3', 3, .9), ('C#4', 4, .9), ('A3', 5, .9), ('C4', 6, .9), ('F#3', 7, .9)], 46.70, .26, q, -.15); [put(brush(.08), 46.70 + q * (j + .5), 1.0, -.2) for j in range(8)]
# 17. well?
put(pad(['G2', 'D3', 'B3', 'E4'], 1.9, .8, .3, .4), 48.55, .22); [put(vibe(hz(x), 1.8, .16), a, 1.0, p) for x, a, p in (('D4', 48.60, -.2), ('G4', 48.92, 0), ('B4', 49.08, .2), ('A4', 49.62, -.1), ('G4', 49.96, .1), ('E4', 50.12, .2))]; put(ub(hz('G1'), .9, .38), 48.60); put(ub(hz('E2'), .8, .34), 49.62); ticks(49.75, 9, .25, .045)
put(pad(['A2', 'E3', 'C4', 'F#4'], 1.6, .8, .3, .4), 50.60, .22); put(ub(hz('A1'), .8, .36), 50.62); [put(vibe(hz(x), 1.6, .16), a, 1.0, p) for x, a, p in (('C5', 50.62, -.2), ('B4', 50.94, .1), ('A4', 51.10, .2))]; put(ub(hz('D2'), .7, .40), 51.60); tune(clar, [('F#4', 0, .30), ('A4', .36, .9)], 51.60, .22, .62, .1); put(celesta(hz('D6'), .9, .16), 51.86, 1.0, .2)
'''.replace("ost_ = ['G3', 'D4', 'B3', 'D4']; ", '')
P2 = P2.replace('48.4', '52.4').replace('FXENV = [(0, 1.3), (52.4, 1.3)]', 'FXENV = [(0, 1.0), (51.3, 1.0), (52.25, 0.0), (52.4, 0.0)]')
P3 = P3.replace('48.4', '52.4').replace('MENV = [(0, 1.0), (52.4, 1.0)]', 'MENV = [(0, 1.0), (49.5, 1.0), (49.75, 1.25), (51.6, 1.25), (52.28, 0.0), (52.4, 0.0)]').replace('v_db - 13 - m_db', 'v_db - 10.5 - m_db')
i = P3.index('IN = [('); j = P3.index('amb = reverb')
P3 = P3[:i] + """OUT = [(-0.3, 7.42, 1), (10.22, 14.24, 1), (22.84, 37.8, 1), (40.84, 52.2, 1)]; bed(air(70, 650), OUT, 0.0050, -0.35); bed(air(90, 1400), OUT, 0.0036, 0.35)   # open air
INS = [(7.42, 10.22, 1), (14.24, 22.84, 1), (37.8, 40.84, 1)]; bed(air(60, 420), INS, 0.0050, 0.1); bed(room(DUR, 34)[:N], INS, 0.0036, -0.2)
""" + P3[j:]
open('body_main.py', 'w').write(HEAD + P1 + SFX + P2 + MUS + P3)

# writes body_main.py for this Short: shared synth helpers (parts.py) + this story's own effects, music and room tones
P1, P2, P3 = eval(open('nm/parts.py').read())
HEAD = '''# ================= THE PEPSI JET: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, in E. A big, silly mid-1990s guitar-and-synth swagger belongs to the jet. The plan to buy it gets the same tune on
# tiptoe (clavinet, plucked bass, bassoon), the courts hear it slow and minor, and it comes back as one lonely electric piano on an empty lawn.
# (It does not quote any real advert, jingle or film music.)
'''
SFX = r'''
B = 0.5
low = lambda x, f=420: norm(filt(x, 30, f))
def turbine(d, pts, whine, vel=1.0, seed=3):   # a jump jet standing on its own exhaust: a wide roar that tears, a low push, two whistling fans
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); tear = .72 + .28 * np.abs(filt(r.standard_normal(n), 14, 60)) / .06
    roar = norm(filt(r.standard_normal(n), 70, 1500) * tear.clip(0, 1.8)) + .55 * norm(filt(r.standard_normal(n), 1500, 6000)) * tear.clip(0, 1.8) + .7 * norm(filt(r.standard_normal(n), 28, 110))
    wf = np.interp(t, *zip(*whine)); w = .060 * np.sin(2 * np.pi * np.cumsum(wf * (1 + .003 * np.sin(2 * np.pi * 7 * t))) / SR) + .038 * np.sin(2 * np.pi * np.cumsum(wf * 1.507) / SR)
    return vel * norm(roar + 2.0 * w) * np.interp(t, *zip(*pts))
def bikes(vel=1.0, seed=4):   # five bicycles going down like dominoes: spokes, bells, one long rattle
    r = np.random.default_rng(seed); n = int(1.5 * SR); x = np.zeros(n)
    for k in range(5):
        a = .06 + .17 * k
        for _ in range(7): i = int((a + abs(r.normal(0, .06))) * SR); m = min(int(.5 * SR), n - i); tm = tt(m); f = r.uniform(700, 3600); x[i:i + m] += r.uniform(.2, .8) * np.sin(2 * np.pi * f * tm) * np.exp(-tm * r.uniform(9, 26))
        i = int((a + .03) * SR); m = min(int(.2 * SR), n - i); tm = tt(m); x[i:i + m] += 1.1 * filt(r.standard_normal(m), 150, 3500) * np.exp(-tm * 34)
        i = int((a + .10) * SR); m = min(int(.7 * SR), n - i); tm = tt(m); x[i:i + m] += .35 * np.sin(2 * np.pi * r.uniform(2050, 2700) * tm) * np.exp(-tm * 6) * (.6 + .4 * np.sin(2 * np.pi * 31 * tm))
    return vel * norm(x)
def fizz(d=.7, vel=1.0, seed=5): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 3500, 13000) * (np.exp(-t * 6) + .10) * (.6 + .8 * r.random(n))) * seg(n, .003, .2)
def disc(vel=1.0, f=2300):   # a little plastic point dropping into a glass jar
    n = int(.45 * SR); t = tt(n); x = np.sin(2 * np.pi * f * t) * np.exp(-t * 16) + .5 * np.sin(2 * np.pi * f * 1.62 * t) * np.exp(-t * 22) + .6 * filt(np.random.default_rng(int(f)).standard_normal(n), 1500, 7000) * np.exp(-t * 150)
    for k, dt in enumerate((.075, .125)): i = int(dt * SR); x[i:] += (.45 - .18 * k) * np.sin(2 * np.pi * f * (1.05 + .07 * k) * t[:n - i]) * np.exp(-t[:n - i] * 26)
    return vel * norm(x)
def glassy(d, vel=1.0, seed=6, rate=16):   # hundreds of bottles shifting against each other
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n + 9000)
    for _ in range(int(rate * d)): i = r.integers(0, max(1, n)); m = 8000; tm = tt(m); f = r.uniform(1500, 4200); x[i:i + m] += r.uniform(.15, 1) ** 1.5 * (np.sin(2 * np.pi * f * tm) * np.exp(-tm * r.uniform(24, 60)) + .5 * np.sin(2 * np.pi * f * 1.71 * tm) * np.exp(-tm * 60))
    return vel * norm(x[:n]) * seg(n, .02, .15)
def tvclick(vel=1.0, seed=7): r = np.random.default_rng(seed); n = int(.7 * SR); t = tt(n); return vel * norm(1.2 * filt(r.standard_normal(n), 600, 5000) * np.exp(-t * 170) + .5 * np.sin(2 * np.pi * 95 * t) * np.exp(-t * 14) + .22 * filt(r.standard_normal(n), 3000, 11000) * np.exp(-t * 7))
def ding(vel=1.0, f=2350): n = int(0.9 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9))
def popx(vel=1.0, f=520): n = int(.13 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * t / .13)) / SR) * np.exp(-t * 26)) * np.minimum(1, t / .003)
def motor(d, vel=1.0, f=170): n = int(d * SR); t = tt(n); ff = f * (.8 + .4 * np.clip(t / d, 0, 1)); s = 2 * ((np.cumsum(ff) / SR) % 1) - 1; return vel * norm(filt(s, 200, 2600) * .6 + .5 * filt(np.random.default_rng(8).standard_normal(n), 600, 3200)) * seg(n, .03, .05)
def tinny(x): return norm(filt(x, 380, 3300, 2))   # out of a television speaker
def tear(d=.26, vel=1.0, seed=9): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 1800, 9500) * (r.random(n) > .45) * np.interp(t, [0, d * .7, d], [.4, 1, .2])) * seg(n, .004, .03)
def mailbox(vel=1.0, seed=10): r = np.random.default_rng(seed); n = int(.9 * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((148, 1, 10), (263, .7, 13), (417, .5, 16), (693, .35, 20), (1180, .2, 26))) + .8 * filt(r.standard_normal(n), 200, 3000) * np.exp(-t * 48))
def traffic(d, vel=1.0, seed=11): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 45, 380) * (.6 + .4 * np.sin(2 * np.pi * .31 * t + seed)) + .25 * filt(r.standard_normal(n), 380, 1600) * (.5 + .5 * np.sin(2 * np.pi * .43 * t)))
def passby(d=1.8, vel=1.0, seed=12): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); e = np.exp(-((t - d / 2) / (d * .2)) ** 2); return vel * norm((filt(r.standard_normal(n), 60, 900) + .4 * filt(r.standard_normal(n), 900, 4000) * e) * e)
def crick(d, vel=1.0, seed=13): n = int(d * SR); t = tt(n); g = np.clip(np.sin(2 * np.pi * 15 * t), 0, 1) * (np.sin(2 * np.pi * .8 * t + seed) > -.2); return vel * norm(np.sin(2 * np.pi * 4300 * t) * filt(g.astype(float), None, 90))
cheer = lambda d, seed, pts: shaped(crowd(d, 1.0, seed), pts)
walla = lambda d, seed: fade(murmur(d, 1.0, seed, 9), .15, .25)
# 1. a jet over the lawn, coming down
fx.add(turbine(3.0, [(0, .55), (1.2, 1), (2.7, .85), (2.92, .5), (3.0, 0)], [(0, 3100), (3, 2350)], 1.0, 3), 0.0, .115, .1); fx.add(shaped(rustle(2.9, 1.0, 60, 1800, 8000, 3), [(0, .3), (1.4, 1), (2.9, .4)]), 0, .020, -.3); flutter(.2, 9, .28, .016, 5); fx.add(paper(1.0, .3), .06, .040, -.1); fx.add(paper(.8, .24), 1.5, .018, -.1)
# 2. rejected
fx.add(shaped(whoosh(.28, 1.0), [(0, .2), (.22, 1), (.28, .2)]), 2.94, .045, .3); fx.add(stampx(1.0), 3.20, .200, .05); fx.add(low(thud(1.0, 21, 90), 500), 3.20, .130); fx.add(paper(1.0, .2), 3.36, .020, .1); fx.add(creak(.25, 1.0, 230, 21), 3.72, .008, .4)
# 3. up the steps
[fx.add(low(boot(1.0, 60 + j), 1500), 4.16 + .235 * j, .040 * (.8 + .4 * hsh(j, 2)), -.15 + .3 * (j % 2)) for j in range(6)]; fx.add(fade(traffic(1.5, 1.0, 11), .06, .12), 4.08, .040, -.3); fx.add(passby(1.4, 1.0, 12), 4.15, .022, .5)
# 4. the corner store
fx.add(ding(1.0, 1568), 5.56, .012, .5); fx.add(ding(1.0, 1244), 5.74, .012, .5); fx.add(fade(low(wind(2.3, 1.0, 30, 120), 260), .1, .15), 5.5, .018); fx.add(walla(2.3, 31), 5.5, .007, .4); fx.add(glassy(1.1, 1.0, 14, 5), 6.4, .009, .5); fx.add(soft(1.0, 40), 6.0, .010, .4); fx.add(soft(1.0, 41), 6.5, .010, .4)
# 5. points into the jar
[fx.add(disc(1.0, f), a, .062, .05) for a, f in ((8.45, 2093), (9.0, 2349), (9.5, 2637), (9.95, 3136))]; fx.add(fizz(.75, 1.0, 5), 7.88, .024, -.3); fx.add(popx(1.0, 340), 7.86, .020, -.3); fx.add(fizz(.6, 1.0, 6), 9.15, .013, .4); fx.add(silk(.4, 1.0, 62), 8.2, .010, .2); fx.add(silk(.4, 1.0, 63), 9.3, .010, -.2)
# 6. the prizes pop up
[(fx.add(popx(1.0, f), a, .060, q), fx.add(low(thud(1.0, 40 + int(f), 210), 1300), a + .13, .030, q)) for a, f, q in ((10.24, 440, -.4), (10.60, 554, 0), (10.95, 659, .4))]; fx.add(paper(1.0, .3), 10.14, .024)
# 7. the television
fx.add(tvclick(1.0), 11.86, .070, .05); fx.add(tinny(turbine(2.7, [(0, .15), (1.0, .5), (2.2, 1), (2.7, 1)], [(0, 2500), (2.7, 2900)], 1.0, 8)), 11.98, .050, .05); fx.add(tinny(cheer(2.2, 9, [(0, .1), (1.0, 1), (2.2, .5)])), 12.3, .018, .05); fx.add(silk(.4, 1.0, 64), 12.2, .012, -.4); fx.add(shaped(whoosh(.9, 1.0), [(0, .1), (.7, 1), (.9, .5)]), 13.62, .040)
# 8. the landing
fx.add(turbine(3.1, [(0, .75), (.5, 1), (1.4, .95), (1.75, .45), (2.6, .16), (3.1, 0)], [(0, 3000), (1.4, 2600), (3.1, 900)], 1.0, 12), 14.44, .118, .15); fx.add(bikes(1.0, 4), 14.86, .070, -.35); fx.add(shaped(rustle(1.7, 1.0, 90, 1500, 8000, 14), [(0, .5), (.6, 1), (1.7, .3)]), 14.46, .030, .2); flutter(14.6, 10, .13, .020, 8); fx.add(cheer(1.6, 11, [(0, .3), (.5, 1), (1.6, .3)]), 14.5, .030, .3); fx.add(boom(1.3, 1.0, 60, 32), 14.50, .070)
# 9. the canopy slides back
fx.add(motor(.55, 1.0), 16.05, .026, .1); fx.add(low(thud(1.0, 23, 180), 1500), 16.60, .050, .1); fx.add(cheer(1.4, 13, [(0, 0), (.6, 1), (1.4, .5)]), 16.4, .020, -.4)
# 10. the price tag
fx.add(clink(1.0, 3), 17.56, .026, .2); [fx.add(creak(.22, 1.0, 420, 30 + j), 17.9 + .75 * j, .006, .25) for j in range(3)]; fx.add(low(thud(1.0, 25, 150), 900), 18.10, .060, .2); [fx.add(lark(1.0, .8, s), a, .006, q) for s, a, q in ((3, 18.6, -.5), (5, 19.6, .5))]; fx.add(walla(2.8, 33), 17.55, .006, .5)
# 11. an idea
fx.add(paper(1.0, .3), 20.55, .020, .1); fx.add(creak(.3, 1.0, 210, 26), 21.0, .010, -.2); fx.add(ding(1.0, 2093), 21.22, .026, -.2); fx.add(ding(1.0, 2637), 21.30, .018, -.2)
# 12. the bottle mountain
fx.add(glassy(2.6, 1.0, 16, 26), 22.38, .040, .1); fx.add(shaped(whoosh(1.9, 1.0), [(0, .1), (.8, 1), (1.9, .2)]), 22.6, .030); fx.add(shaped(low(wind(2.5, 1.0, 26, 240), 600), [(0, .2), (1.4, 1), (2.5, .5)]), 22.42, .030); fx.add(fizz(.6, 1.0, 9), 22.5, .014, .2)
# 13. bundles on the table
[fx.add(low(tap(1.0), 1900), 25.1 + 1.35 * (i / 70) ** .9 + .16, .034 * (.7 + .5 * hsh(i, 4)), .3 * (-1) ** i) for i in range(0, 70, 3)]; [fx.add(paper(1.0, .14), 25.15 + .21 * j, .012, -.3 + .1 * j) for j in range(7)]; fx.add(shaped(low(crackle(2.0, 1.0, 14), 3000), [(0, 1), (2.0, 1)]), 25.0, .008, -.6); fx.add(low(thud(1.0, 27, 120), 700), 26.50, .050)
# 14. in the post
fx.add(creak(.22, 1.0, 330, 29), 27.42, .020, -.2); fx.add(paper(1.0, .2), 27.62, .020, -.1); fx.add(mailbox(1.0), 27.86, .090, -.2); [fx.add(lark(1.0, .8, s), a, .008, q) for s, a, q in ((3, 27.2, .5), (5, 27.9, -.5))]; fx.add(shaped(rustle(1.3, 1.0, 30, 1500, 6000, 17), [(0, .5), (1.3, .5)]), 27.08, .006, .5)
# 15. the check
fx.add(tear(.24, 1.0), 28.43, .036, .1); fx.add(paper(1.0, .3), 28.66, .034); fx.add(creak(.3, 1.0, 200, 24), 29.95, .010, .3); fx.add(cheer(.55, 17, [(0, 0), (.12, 1), (.55, 0)]), 29.80, .012, .3); fx.add(paper(1.0, .16), 30.05, .012)
# 16. the letter
fx.add(paper(1.0, .3), 30.70, .036); fx.add(stampx(1.0), 31.12, .040, .05); fx.add(paper(1.0, .2), 31.7, .012)
# 17. not a prize
[fx.add(shaped(whoosh(.36, 1.0), [(0, .3), (.2, 1), (.36, .2)]), a, .020, .3) for a in (32.55, 33.10)]; fx.add(low(popx(1.0, 200), 900), 32.98, .060, .2); fx.add(low(popx(1.0, 150), 900), 33.12, .060, .2); [fx.add(silk(.2, 1.0, 66 + j), 32.7 + .32 * j, .010, 0) for j in range(4)]
# 18. so he sued
fx.add(paper(1.0, .25), 34.62, .024, .1); fx.add(low(thud(1.0, 28, 170), 2200), 34.92, .110, .1); fx.add(paper(1.0, .2), 34.94, .030, .1); fx.add(shaped(whoosh(.3, 1.0), [(0, .2), (.24, 1), (.3, .2)]), 35.20, .030, .3); fx.add(stampx(1.0), 35.48, .170, .15); fx.add(low(thud(1.0, 29, 95), 500), 35.48, .070)
# 19. the judge; the public; the television on its trolley
fx.add(paper(1.0, .3), 36.2, .020); fx.add(paper(1.0, .3), 37.0, .012); fx.add(walla(1.8, 71), 35.9, .0045, -.4); fx.add(walla(1.7, 72), 37.68, .010, .2); [fx.add(silk(.24, 1.0, 70 + j), 37.8 + .3 * j, .010, -.4 + .2 * j) for j in range(5)]; fx.add(creak(.3, 1.0, 180, 31), 38.6, .010, -.3)
fx.add(tvclick(1.0), 39.40, .024, .4); fx.add(tinny(turbine(2.1, [(0, .4), (.8, 1), (2.1, .3)], [(0, 2900), (2.1, 2300)], 1.0, 15)), 39.42, .018, .45); fx.add(cheer(.9, 19, [(0, 0), (.3, 1), (.9, 0)]), 40.62, .012, -.3)
# 20. back up the steps
[fx.add(low(boot(1.0, 80 + j), 1500), 41.52 + .217 * j, .040 * (.8 + .4 * hsh(j, 3)), -.15 + .3 * (j % 2)) for j in range(5)]; fx.add(fade(traffic(1.05, 1.0, 16), .06, .12), 41.46, .040, .3); fx.add(passby(1.0, 1.0, 14), 41.5, .022, -.5)
# 21. affirmed
fx.add(creak(.3, 1.0, 190, 33), 42.6, .010, .3); fx.add(walla(.8, 73), 42.42, .005); fx.add(stampx(1.0), 43.40, .170, .05); fx.add(low(thud(1.0, 30, 85), 500), 43.40, .130); fx.add(paper(1.0, .2), 43.6, .018)
# 22. an empty landing pad and a paper aeroplane
fx.add(shaped(low(wind(1.6, 1.0, 27, 260), 700), [(0, .3), (.8, 1), (1.6, .6)]), 44.08, .030); fx.add(shaped(silk(1.4, 1.0, 75), [(0, .2), (.8, 1), (1.4, .1)]), 44.12, .018, -.3); fx.add(tap(1.0), 45.56, .022, 0); fx.add(paper(1.0, .14), 45.57, .018); fx.add(lark(1.0, .8, 3), 44.5, .008, .5)
# 23. or is it?
fx.add(turbine(3.95, [(0, .30), (1.4, .42), (1.9, 1), (2.9, .9), (3.7, .25), (3.95, 0)], [(0, 2300), (1.6, 2700), (3.95, 3300)], 1.0, 18), 45.64, .070, .2); fx.add(paper(1.0, .22), 46.86, .024, .1); fx.add(fade(crick(3.8), .3, .5), 45.7, .003, -.5); flutter(47.2, 5, .3, .012, 11)
'''
LIB = open('muslib.txt').read()
MUS = LIB + r'''
def gtr(notes, d, v=0.2, drive=5.0, mute=False, tone=3600, seed=1):   # an electric guitar through a small, hot amplifier: strings, then a soft clipper, then a speaker
    n = int((d + .06) * SR); t = tt(n); x = np.zeros(n); r = np.random.default_rng(seed)
    for k, nm in enumerate(notes):
        f = hz(nm) if isinstance(nm, str) else nm; fr = f * (1 + .0022 * np.sin(2 * np.pi * 5.4 * t) * np.clip((t - .18) / .2, 0, 1)) * (1 + .006 * np.exp(-t * 60)); ph = np.cumsum(fr) / SR + r.uniform(0, 1)
        x += (2 * (ph % 1) - 1) * .7 + .5 * np.sign(np.sin(2 * np.pi * ph * 1.0012))
    x = filt(x / len(notes) ** .5, 85, 2600, 2) * (np.exp(-t * (26 if mute else 1.1))) + .5 * filt(r.standard_normal(n), 900, 5000) * np.exp(-t * 240)
    y = np.tanh(x * drive) - .18 * np.tanh(x * drive) ** 2; return v * norm(filt(y, 95, tone, 2)) * np.minimum(1, t / .002) * np.clip((d + .06 - t) / .06, 0, 1)
def pw(root, at, d, v=.3, mute=False, pan=0.0, third=None):   # a power chord, doubled left and right
    f = hz(root); ns = [f, f * 1.4983, f * 2] + ([f * third] if third else [])
    put(gtr(ns, d, v, 5.5, mute, 3400, 1), at, 1.0, -.62 + pan); put(gtr([q * 1.003 for q in ns], d, v * .95, 5.0, mute, 3000, 2), at + .008, 1.0, .62 + pan)
def lead(seq, t0, bt, v=.25, oct_=1.0, pan=.1, leg=.95):   # the jet's tune: guitar with a bright synthesizer brass on top
    for q, s, d in seq: put(gtr([hz(q) * oct_], d * bt * leg, v, 3.2, False, 4600, 3), t0 + s * bt, .8, pan); put(brass([hz(q) * oct_], d * bt * leg, v * .9, .015, .06, 4600), t0 + s * bt, .8, -pan)
def sb(f, d=.3, v=.4, cut=900, pop=False):   # a slapped bass
    n = int((d + .04) * SR); t = tt(n); ph = np.cumsum(np.full(n, f)) / SR; s = 2 * (ph % 1) - 1; x = filt(s, 35, 300, 2) + filt(s, 200, cut * 2.4, 2) * np.exp(-t * 16) * (1.3 if pop else .7) + (.6 if pop else .2) * filt(np.random.default_rng(4).standard_normal(n), 1200, 6000) * np.exp(-t * 160)
    return v * norm(x) * np.minimum(1, t / .003) * np.exp(-t * 2.2) * np.clip((d + .04 - t) / .04, 0, 1)
def bass(seq, t0, bt, v=.42): [put(sb(hz(q), d * bt * .9, v * (1.0 if not p else .8), 900, p), t0 + s * bt) for q, s, d, p in seq]
def clav(notes, d, v=.2):   # a clavinet: thin, quacking, damped
    n = int((d + .05) * SR); t = tt(n); x = np.zeros(n)
    for nm in notes: ph = np.cumsum(np.full(n, hz(nm))) / SR; x += np.where(ph % 1 < .22, 1.0, -.28)
    x = filt(x, 220, 4800, 2); q = filt(x, 700, 1500, 2) * (.4 + .9 * np.exp(-t * 22)); return v * norm(x * .5 + q) * np.exp(-t * 7) * np.minimum(1, t / .001) * np.clip((d + .05 - t) / .05, 0, 1)
def ep(f, d=2.0, v=.15):   # a glassy 1990s electric piano
    n = int(d * SR); t = tt(n); m = np.sin(2 * np.pi * f * 14 * t) * .55 * np.exp(-t * 14); return v * norm(np.sin(2 * np.pi * f * t + .9 * np.sin(2 * np.pi * f * t) * np.exp(-t * 2.4) + m) * np.exp(-t * 1.7) + .35 * np.sin(2 * np.pi * f * 1.003 * t) * np.exp(-t * 1.4)) * seg(n, .002, .25)
def eps(ch, at, d=1.6, v=.13, roll=.012): [put(ep(hz(q), d, v), at + roll * k, 1.0, -.35 + .7 * k / max(1, len(ch) - 1)) for k, q in enumerate(ch)]
def gsn(v=.3): n = int(.30 * SR); t = tt(n); return v * norm(.8 * filt(np.random.default_rng(6).standard_normal(n), 500, 9000) * np.where(t < .17, np.exp(-t * 5), np.exp(-.85) * np.exp(-(t - .17) * 60)) + np.sin(2 * np.pi * np.cumsum(185 * (1 + .5 * np.exp(-t * 60))) / SR) * np.exp(-t * 22))   # a snare in a big gated room
def kit(t0, q, n, pat, v=1.0, h=.055):   # sixteenths: k kick, s snare, g ghost, b both, o open hat; hats on the eighths
    for j in range(n):
        p = pat[j % len(pat)]; a = t0 + j * q / 4
        if p in 'kb': put(kick(.46 * v), a)
        if p in 'sb': put(gsn(.30 * v), a, 1.0, .05)
        if p == 'g': put(snap(.07 * v), a, 1.0, .1)
        if p == 'o': put(hat(.09 * v, .22), a, 1.0, .3)
        elif j % 2 == 0: put(hat(h * v * (1.3 if j % 4 == 0 else .85)), a, 1.0, .3)
def horns(ch, at, d, v=.3, b=3400): put(brass(ch, d, v, .012, .07, b), at, 1.0, -.15)
# ---- the tune, in E (4 beats each)
T1 = [('E4', 0, .5), ('B4', .5, 1.0), ('A4', 1.5, .5), ('C#5', 2, .75), ('B4', 2.75, .25), ('G#4', 3, .9)]
T2 = [('E4', 0, .5), ('B4', .5, 1.0), ('D5', 1.5, .5), ('C#5', 2, .5), ('A4', 2.5, .5), ('B4', 3, .95)]
TM = [('E4', 0, .5), ('B4', .5, 1.0), ('A4', 1.5, .5), ('C5', 2, .75), ('B4', 2.75, .25), ('G4', 3, .9)]
TN = [('E4', 0, .5), ('B4', .5, 1.0), ('D5', 1.5, .5), ('C5', 2, .5), ('A4', 2.5, .5), ('F#4', 3, .95)]
plus = lambda seq, k: [(a, b + k, d) for a, b, d in seq]
# 1. swagger: the jet over the lawn
q = .365 * 2; put(cymbal(.40, 2.2), 0.0, 1.0, .2); kit(0.0, q, 16, 'k.gkb..gk.kgb.gg', 1.0); [pw(r, a * q, d * q * .92, .34) for r, a, d in (('E2', 0, .7), ('E2', .75, .22), ('G2', 1, .7), ('A2', 1.75, .8), ('E2', 2.75, .22), ('D3', 3, .45), ('A2', 3.5, .45))]
bass([('E1', 0, .5, 0), ('E2', .75, .2, 1), ('G1', 1, .6, 0), ('A1', 1.75, .5, 0), ('A2', 2.25, .2, 1), ('E2', 2.75, .2, 1), ('D2', 3, .4, 0), ('A1', 3.5, .4, 0)], 0.0, q, .46); lead(T1, 0.02, q, .24, 1.0)
# 2. no
put(boom(1.3, 1.0, 55, 30), 3.20, .30); horns(['E3', 'A#3', 'E4', 'G4'], 3.20, .20, .42); pw('E2', 3.20, .20, .34); put(rev_cymbal(.5, .22), 2.72); [put(sb(hz(x), .12, .34), 3.56 + .14 * j) for j, x in enumerate(['E2', 'D#2', 'D2', 'C#2'])]
# 3. up the courthouse steps
q = .35; st(['A1', 'E2', 'C3', 'A3'], 4.10, .68, .34, .06, .1, 1900); st(['B1', 'F#2', 'D#3', 'B3'], 4.80, .70, .36, .06, .1, 2100); drums(4.12, 5.52, 8, 'b.s.b.ss', .26); put(timp(hz('A2'), .5), 4.12); put(timp(hz('B2'), .55), 4.82); br([('A3', 0, .9), ('C4', 1, .9), ('B3', 2, 1.6)], 4.12, q, .30, -.2)
# 4-6. 1995: a bright shop-radio groove
q = 6.2 / 14; CHD = [('E2', ['G#4', 'B4', 'E5']), ('E2', ['G#4', 'B4', 'E5']), ('C#2', ['G#4', 'C#5', 'E5']), ('A1', ['A4', 'C#5', 'E5']), ('B1', ['F#4', 'B4', 'D#5']), ('E2', ['G#4', 'B4', 'E5']), ('B1', ['F#4', 'A4', 'D#5'])]
kit(5.52, q, 56, 'k.g.s..kk.g.s.go', .72, .045)
for j, (r, ch) in enumerate(CHD):
    a = 5.52 + 2 * j * q; bass([(r, 0, .7, 0), (r[:-1] + str(int(r[-1]) + 1), .75, .2, 1), (r, 1.25, .5, 0), (r[:-1] + str(int(r[-1]) + 1), 1.75, .2, 1)], a, q, .36); eps(ch, a, 1.1, .16); eps(ch, a + .75 * q, .6, .10); [put(clav([ch[1], ch[2]], .10, .13), a + (.5 + .5 * k) * q, 1.0, .4) for k in (0, 2)]
tune(lambda f, d, v: brass([f], d, v, .015, .05, 3600), T1 + plus(T2, 4), 5.52, .22, q, .15); tune(lambda f, d, v: ep(f * 2, max(.5, d + .3), v), T1[:4] + [('G#4', 3, 1.2)], 5.52 + 8 * q, .17, q, -.1)
[put(mar(hz(x), .30), a, 1.0, p) for x, a, p in (('E5', 10.24, -.3), ('G#5', 10.60, 0), ('B5', 10.95, .3))]; hrp(['E5', 'G#5', 'B5', 'E6'], 11.05, .05, .13)
# 7. the advert: the big tune trapped in a small speaker, then out
put(pad(['E2', 'B2', 'E3', 'F#3'], 2.7, .9, .5, .3), 11.74, .22); tv = np.zeros((2, N)); q = .35
for k, x in enumerate(['E3', 'G3', 'A3', 'E3', 'D4', 'A3', 'B3']): put(gtr([hz(x), hz(x) * 1.4983], .30, .34, 5), 12.02 + .35 * k, 1.0, 0, tv)
[put(gsn(.30), 12.02 + .70 * k + .35, 1.0, 0, tv) for k in range(4)]; [put(kick(.4), 12.02 + .70 * k, 1.0, 0, tv) for k in range(4)]
tv = np.stack([filt(c, 420, 3000, 2) for c in tv]) * .62 * np.clip((14.5 - tt(N)) / .1, 0, 1); music += tv
put(riser(1.5, .5, 300, 7000), 13.02, .30); put(rev_cymbal(1.4, .45), 13.10); [put(tabor(.05 + .012 * j, True, j), 13.55 + .0594 * j, 1.0, .1) for j in range(16)]; st(['B1', 'B2', 'F#3'], 13.0, 1.45, .28, .9, .05, 1500)
# 8-9. a teenager, arriving at school
q = .375; put(cymbal(.50, 2.6), 14.5, 1.0, .25); put(kick(.6), 14.5); kit(14.5, q, 32, 'k..kb.g.k.k.b.gg', 1.05, .06); [pw(r, 14.5 + a * q, d * q * .95, .36, False, 0.0, None) for r, a, d in (('E2', 0, 1.4), ('E2', 1.5, .45), ('A2', 2, 1.4), ('B2', 3.5, .45), ('E2', 4, 1.4), ('D3', 5.5, .45), ('A2', 6, 1.0), ('B2', 7, .95))]
bass([('E1', 0, .9, 0), ('E2', 1.5, .3, 1), ('A1', 2, .9, 0), ('B1', 3.5, .4, 0), ('E1', 4, .9, 0), ('D2', 5.5, .4, 0), ('A1', 6, .8, 0), ('B1', 7, .8, 0)], 14.5, q, .46); lead(T1 + plus(T2, 4), 14.5, q, .30, 2.0 ** 0)
# 10. seven million: the groove cools to bass and clavinet, one big number
q = 2.9 / 8; kit(17.5, q, 32, 'k.g.s.gkk.g.s.g.', .62, .05); bass([('E1', 0, .8, 0), ('E2', .75, .2, 1), ('G1', 1, .4, 0), ('A1', 1.5, .8, 0), ('E2', 2.5, .2, 1), ('D2', 3, .4, 0), ('B1', 3.5, .4, 0), ('E1', 4, .8, 0), ('E2', 4.75, .2, 1), ('G1', 5, .4, 0), ('A1', 5.5, .8, 0), ('B1', 7, .8, 0)], 17.5, q, .42)
[put(clav(['E4', 'G4', 'B4'] if k % 4 < 2 else ['E4', 'A4', 'C#5'], .09, .17), 17.5 + q * (.5 + k * .75), 1.0, .35 * (-1) ** k) for k in range(10)]; horns(['E3', 'B3', 'E4', 'G#4', 'B4'], 18.10, .55, .40); put(timp(hz('E2'), .5), 18.10); put(cymbal(.26, 1.4), 18.10, 1.0, .2); horns(['E4', 'G#4', 'B4'], 19.04, .14, .28); horns(['D4', 'F#4', 'A4'], 19.23, .14, .28); horns(['E4', 'G#4', 'B4'], 19.42, .5, .32)
# 11. hang on
q = .40; pz([('E3', 0, 1), ('B3', .5, .7), ('G3', 1, .8), ('B3', 1.5, .7), ('A3', 2, 1), ('E3', 2.5, .7), ('B2', 3, .9)], 20.42, .44, q); eps(['E4', 'G4', 'B4', 'D5'], 20.42, 1.0, .14); put(cel_ := celesta(hz('B5'), 1.6, .20), 21.22, 1.0, -.1); hrp(['E5', 'G#5', 'B5', 'E6', 'G#6'], 21.24, .045, .17); eps(['E4', 'G#4', 'C#5', 'E5'], 21.24, 1.4, .17); tune(clar, [('B4', 2.6, .5), ('C#5', 3.1, .5), ('E5', 3.6, 1.1)], 20.42, .20, q, .2)
# 12. a mountain of cola: everything climbs
q = .32; [put(pizz(hz(x), vel=.30 + .008 * j), 22.42 + .16 * j, 1.0, .25 * (-1) ** j) for j, x in enumerate(['E3', 'G#3', 'B3', 'E4', 'F#3', 'A3', 'C#4', 'F#4', 'G#3', 'B3', 'E4', 'G#4', 'A3', 'C#4', 'E4', 'A4'])]; st(['E2', 'B2', 'G#3'], 22.42, .66, .24, .2, .1, 1500); st(['F#2', 'C#3', 'A3'], 23.06, .66, .27, .1, .1, 1700); st(['G#2', 'E3', 'B3'], 23.70, .66, .30, .1, .1, 1900); st(['A2', 'E3', 'C#4', 'E4'], 24.32, .66, .34, .1, .1, 2300)
[put(tabor(.05 + .006 * j, True, j), 23.4 + .08 * j, 1.0, .15) for j in range(19)]; horns(['A3', 'C#4', 'E4', 'A4'], 24.50, .46, .36); put(cymbal(.24, 1.0), 24.50, 1.0, .2); kit(22.42, .64, 14, 'k...g...k...g...', .5, .04)
# 13-14. the plan: the tune on tiptoe
q = .35; creep(24.98, 6, q, ['E2', 'G2', 'A2'], .52, .11); tune(bassoon, tr(TM, -1) + [('A3', 4, .5), ('C4', 4.5, .5), ('B3', 5, .9)], 24.98, .30, q, -.15); [put(clav(c, .10, .16), 24.98 + q * (k + .5), 1.0, .35) for k, c in enumerate([['E4', 'G4', 'B4'], ['E4', 'G4', 'B4'], ['D4', 'G4', 'B4'], ['D4', 'G4', 'B4'], ['E4', 'A4', 'C5'], ['D#4', 'F#4', 'B4']])]; kit(24.98, q, 24, 'k...g.g.k.g.g...', .5, .045)
q = .34; creep(27.08, 4, q, ['E2', 'G2'], .50, .10); tune(clar, TN, 27.08, .24, q, .2); [put(clav(['E4', 'G4', 'B4'], .10, .15), 27.08 + q * (k + .5), 1.0, .35) for k in range(4)]; kit(27.08, q, 16, 'k...g.g.', .5, .045)
# 15. ta-da. silence. a gulp.
put(cymbal(.36, 1.8), 28.70, 1.0, .2); horns(['E3', 'B3', 'E4', 'G#4', 'B4', 'E5'], 28.70, .92, .46, 3800); put(timp(hz('E2'), .6), 28.70); st(['E2', 'B2', 'G#3', 'E4', 'B4'], 28.70, .92, .34, .03, .08, 2600); hrp(['E4', 'G#4', 'B4', 'E5', 'G#5', 'B5', 'E6'], 28.74, .05, .18); [put(tabor(.10 + .02 * j, True, j), 28.42 + .07 * j, 1.0, .1) for j in range(4)]
wah('B3', 'A#3', 29.90, .22, .24); wah('A3', 'G#3', 30.16, .22, .24); wah('G3', 'E3', 30.42, .30, .26)
# 16. the letter
eps(['E3', 'B3', 'E4', 'G4'], 30.76, 1.5, .17); put(piano(hz('E2'), 1.8, .5), 31.10); put(piano(hz('A#2'), 1.6, .34), 31.10); st(['E2', 'A#2', 'G3'], 31.10, 1.05, .30, .05, .15, 1500); tune(clar, [('B4', 0, .8), ('A4', 1, .8), ('G4', 2, 1.3)], 31.14, .20, .35, .2)
# 17. never a prize
q = 2.3 / 6; creep(32.28, 6, q, ['E2', 'C2', 'B1'], .52, .11); tune(bassoon, tr(TN, -1) + [('G3', 4, .5), ('F#3', 4.5, .5), ('E3', 5, .85)], 32.28, .32, q, -.15); [put(mar(hz(x), .26), a, 1.0, .2) for x, a in (('A#4', 32.98), ('E4', 33.12))]
# 18. so he sued
q = .34; drums(34.58, 35.92, 16, 's.ssb.s.S.ssb.rs', .20); pw('E2', 34.92, .42, .34); put(timp(hz('E2'), .6), 34.92); horns(['E3', 'B3', 'E4'], 34.92, .30, .34); pw('B1', 35.48, .40, .36); put(timp(hz('B2') / 2, .6), 35.48); horns(['D#3', 'B3', 'F#4'], 35.48, .36, .40)
# 19. the ruling: the tune as a slow hymn
sq(['C#2', 'G#2', 'E3', 'C#4'], 35.94, .92, .36, .12, .1, 1700); sq(['A1', 'E2', 'C#3', 'A3'], 36.84, .86, .36, .1, .08, 1700); put(organ(['C#3', 'G#3', 'E4'], .88, .15), 35.94); put(organ(['A2', 'E3', 'C#4'], .82, .15), 36.84); tune(horn, [('E3', 0, .5), ('B3', .5, 1), ('A3', 1.5, .5), ('C#4', 2, 1.0), ('B3', 3, .9)], 35.96, .32, .44); put(timp(hz('C#3') / 2, .4), 35.94)
q = .41; pz([('B2', 0, 1), ('F#3', .5, .7), ('D#3', 1, .8), ('F#3', 1.5, .7), ('E2', 2, 1), ('B2', 2.5, .7), ('G#2', 3, .8), ('B2', 3.5, .7)], 37.72, .46, q); [put(woodblock(.12, 900 if k % 2 else 1150), 37.72 + q * (k + .5), 1.0, .3) for k in range(4)]; tune(clar, [('F#4', 0, .5), ('D#4', .5, .5), ('F#4', 1, .5), ('D#4', 1.5, .5), ('E4', 2, .5), ('G#4', 2.5, .5), ('B4', 3, .9)], 37.72, .24, q, .2); sq(['B2', 'F#3', 'D#4'], 37.72, .8, .16, .1, .1, 1500); sq(['E2', 'B2', 'G#3'], 38.54, .8, .16, .1, .1, 1500)
# 20. evidently a joke: the swagger, very small
tv = np.zeros((2, N)); [put(gtr([hz(x), hz(x) * 1.4983], .24, .34, 5), 39.42 + .30 * k, 1.0, .3, tv) for k, x in enumerate(['E3', 'G3', 'A3', 'E3', 'D4', 'A3', 'E3'])]; music += np.stack([filt(c, 480, 2800, 2) for c in tv]) * .34
q = .425; pz([('A2', 0, 1), ('E3', .5, .7), ('C#3', 1, .8), ('E3', 1.5, .7), ('B2', 2, 1), ('F#3', 2.5, .7), ('B2', 3, .9), ('D#3', 3.5, .7)], 39.38, .44, q); eps(['A3', 'C#4', 'E4'], 39.38, .8, .12); eps(['A3', 'B3', 'D#4'], 40.23, .8, .12); wah('E4', 'D#4', 40.70, .22, .20); wah('C4', 'B3', 40.98, .34, .22)
# 21. again, up the steps; again, no
drums(41.52, 42.45, 8, 'b.s.b.ss', .26); st(['A1', 'E2', 'C3', 'A3'], 41.50, .46, .34, .05, .08, 1900); st(['B1', 'F#2', 'D#3', 'B3'], 41.96, .48, .36, .05, .06, 2100); br([('A3', 0, .9), ('C4', 1, .9), ('D#4', 2, .7)], 41.52, .32, .32, -.2); put(timp(hz('A2'), .5), 41.52)
st(['C2', 'G2', 'E3', 'C4'], 42.44, .92, .36, .05, .06, 1900); put(troll(hz('E2'), .80, .08, .9, 18), 42.52, .5); put(rev_cymbal(.8, .30), 42.60); put(boom(1.4, 1.0, 55, 30), 43.40, .34); horns(['E3', 'B3', 'E4', 'G4'], 43.40, .30, .46, 2800); pw('E2', 43.40, .40, .34); put(timp(hz('E2'), .7), 43.40)
# 22. one lonely electric piano
tune(lambda f, d, v: ep(f, max(.9, d + .7), v), [('E4', 0, .5), ('B4', .5, 1), ('A4', 1.5, .5), ('C#5', 2, 1.0), ('B4', 3, .8)], 44.14, .30, .40, .05); eps(['A2', 'E3', 'C#4'], 44.14, 1.0, .15); eps(['F#2', 'E3', 'A3'], 44.94, 1.0, .14)
# 23. the question: a held breath, then the swagger peeks back over the roof
put(pad(['B1', 'F#2', 'B2', 'E3'], 1.7, .8, .3, .3), 45.66, .24); eps(['B2', 'A3', 'C#4', 'F#4'], 45.68, 1.6, .16); [put(ep(hz(x), 1.2, .15), 46.02 + .24 * j, 1.0, .2 * (-1) ** j) for j, x in enumerate(['F#4', 'A4', 'B4', 'C#5'])]; put(rev_cymbal(.6, .22), 46.62)
q = .3625; kit(47.20, q, 16, 'k..kb.g.k.k.b.gg', .80, .05); [pw(r, 47.20 + a * q, d * q * .9, .28) for r, a, d in (('E2', 0, .7), ('E2', .75, .22), ('G2', 1, .7), ('A2', 1.75, 1.0), ('D3', 3, .45), ('B2', 3.5, .45))]; bass([('E1', 0, .5, 0), ('E2', .75, .2, 1), ('G1', 1, .6, 0), ('A1', 1.75, .8, 0), ('D2', 3, .4, 0), ('B1', 3.5, .4, 0)], 47.20, q, .42); lead(T1, 47.20, q, .24)
pw('E2', 48.65, .90, .30, False, 0.0, 2.5198); put(cymbal(.30, 1.8), 48.65, 1.0, .2); put(kick(.5), 48.65); put(sb(hz('E1'), .8, .44), 48.65); horns(['E4', 'G#4', 'B4'], 48.65, .60, .30); hrp(['E5', 'G#5', 'B5', 'E6'], 48.70, .06, .13)
'''.replace('cel_ := ', '')
P2 = P2.replace('48.4', '49.6').replace('FXENV = [(0, 1.3), (49.6, 1.3)]', 'FXENV = [(0, 1.0), (48.7, 1.0), (49.4, 0.0), (49.6, 0.0)]')
P3 = P3.replace('48.4', '49.6').replace('MENV = [(0, 1.0), (49.6, 1.0)]', 'MENV = [(0, 1.0), (47.0, 1.0), (47.25, 1.15), (48.8, 1.15), (49.45, 0.0), (49.6, 0.0)]').replace('v_db - 13 - m_db', 'v_db - 10.5 - m_db')
i = P3.index('IN = [('); j = P3.index('amb = reverb')
P3 = P3[:i] + """OUT = [(-0.3, 2.92, 1), (4.12, 5.52, 1), (14.5, 20.4, 1), (22.4, 24.96, 1), (27.06, 28.42, 1), (41.5, 42.45, 1), (44.1, 49.4, 1)]; bed(air(70, 650), OUT, 0.0050, -0.35); bed(air(90, 1400), OUT, 0.0036, 0.35)   # open air
INS = [(2.92, 4.12, 1), (5.52, 14.5, 1), (20.4, 22.4, 1), (24.96, 27.06, 1), (28.42, 41.5, 1), (42.45, 44.1, 1)]; bed(air(60, 420), INS, 0.0050, 0.1); bed(room(DUR, 34)[:N], INS, 0.0036, -0.2)
""" + P3[j:]
open('body_main.py', 'w').write(HEAD + P1 + SFX + P2 + MUS + P3)

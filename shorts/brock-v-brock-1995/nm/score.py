# writes body_main.py for this Short: shared synth helpers (parts.py) + this story's own effects, music and room tones
P1, P2, P3 = eval(open('nm/parts.py').read())
HEAD = '''# ================= BROCK v. BROCK: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, in D Dorian, a scale that reads the same upside down. The plaintiff is a clarinet on the left. The defendant is a
# bassoon on the right, playing exactly the same tune turned upside down around the note D. When both play at once, the tune argues with itself.
'''
SFX = open('nm/sfxlib.txt').read() + r'''
def chirp_siren(d, vel=1.0, f0=620, f1=1250, rate=3.2):   # a 1990s patrol car's yelp, heard from across the lot
    n = int(d * SR); t = tt(n); f = f0 + (f1 - f0) * (.5 - .5 * np.cos(2 * np.pi * rate * t)) ; ph = np.cumsum(f) / SR; x = 2 * (ph % 1) - 1; return vel * norm(filt(x, 500, 3200))
def gulp(vel=1.0, seed=3): n = int(.16 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(240 + 260 * (t / .16) ** 2) / SR) * np.sin(np.pi * t / .16) ** 2 + .1 * filt(np.random.default_rng(seed).standard_normal(n), 300, 1800) * np.sin(np.pi * t / .16))
def buzzn(d, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm(filt(np.sign(np.sin(2 * np.pi * 120 * t)) * (.8 + .2 * np.sin(2 * np.pi * 7.3 * t)), 200, 2400))   # a neon sign
def tube(d, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 120 * t) + .5 * np.sin(2 * np.pi * 240 * t) + .22 * np.sin(2 * np.pi * 360 * t))   # fluorescent ballast
def bars(vel=1.0, seed=6):   # a steel barred door sliding, riding on its rollers
    r = np.random.default_rng(seed); n = int(.68 * SR); t = tt(n); x = .8 * filt(r.standard_normal(n), 120, 900) * (.6 + .4 * np.abs(np.sin(2 * np.pi * 13 * t))) + .35 * filt(r.standard_normal(n), 1500, 4200) * np.abs(np.sin(2 * np.pi * 9 * t)) ** 4; return vel * norm(x) * np.interp(t, [0, .1, .6, .68], [0, .6, 1, .7])
def clang(vel=1.0, seed=8):   # ... and home: a flat, ringing slam and the bolt
    r = np.random.default_rng(seed); n = int(1.5 * SR); t = tt(n); x = sum(a * np.sin(2 * np.pi * f * t + f) * np.exp(-t * d) for f, a, d in ((118, 1, 7), (263, .7, 5), (411, .55, 5.5), (688, .4, 6), (1130, .3, 8), (1870, .18, 11))) + 1.1 * filt(r.standard_normal(n), 80, 3800) * np.exp(-t * 38); i = int(.13 * SR); m = n - i; x[i:] += .45 * filt(r.standard_normal(m), 900, 5200) * np.exp(-t[:m] * 70); return vel * norm(x) * np.minimum(1, t / .0015)
def chain(d, vel=1.0, seed=5):   # chain-link mesh being shaken or rolled
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n)
    for k in range(int(d * 60)):
        i = int(r.uniform(0, d - .05) * SR); m = min(int(.05 * SR), n - i); tm = tt(m); x[i:i + m] += r.uniform(.2, 1) * np.sin(2 * np.pi * r.uniform(2200, 5600) * tm) * np.exp(-tm * 120)
    return vel * norm(x + .25 * filt(r.standard_normal(n), 900, 4500))
def riffle(d, vel=1.0, seed=4, rate=46):   # a thumb run down a stack of banknotes
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n)
    for k in range(int(d * rate)): i = int(k / rate * SR); m = min(int(.018 * SR), n - i); x[i:i + m] += r.uniform(.6, 1) * filt(r.standard_normal(int(.018 * SR)), 1200, 7500)[:m] * np.exp(-tt(m) * 190)
    return vel * norm(x)
def till(vel=1.0):   # an old cash register: two bells and the drawer
    x = np.zeros(int(1.2 * SR)); a = ding(1.0, 2637, 1.0); b = ding(1.0, 3136, 1.0); c = clack(1.0, 5); x[:len(c)] += .5 * c; i = int(.05 * SR); x[i:i + len(a)] += a; i = int(.13 * SR); x[i:i + len(b)] += .8 * b; return vel * norm(x)
def click2(vel=1.0, seed=3): return clack(vel, seed)[:int(.12 * SR)] * seg(int(.12 * SR), .0005, .05)
shoe = lambda t0, t1, dt, vol, seed=1, pan=0.0, f=2200, stop=None: [fx.add(low(soft(1.0, seed + j), f), t0 + dt * j, vol * (.8 + .4 * hsh(j, seed)), pan + .06 * (-1) ** j) for j in range(int((t1 - t0) / dt) + 1)]
yard = lambda t0, d, vol, seed: (fx.add(fade(low(walla(d, seed), 1600), .15, .2), t0, vol, -.4), [fx.add(low(thud(1.0, seed + j, 150), 1300), t0 + .28 + .47 * j, vol * 1.6, -.5) for j in range(int((d - .3) / .47))])
hallw = lambda t0, d, vol, seed: (fx.add(fade(low(walla(d, seed), 1300), .15, .25), t0, vol, .3), fx.add(fade(low(crowd(d, 1.0, seed + 1, .4), 900), .2, .3), t0, vol * .35, -.5))
# 1. one man at two tables
fx.add(shaped(whoosh(.5, 1.0), [(0, .2), (.18, 1), (.5, 0)]), 0.0, .036, 0); hallw(0.0, 3.3, .016, 11); [fx.add(silk(.2, 1.0, 20 + j), a, .018, p) for j, (a, p) in enumerate(((.10, -.4), (.14, .4), (.72, -.4), (1.20, .4)))]; fx.add(scribble(.22, 1.0, 4), .66, .008, .1)
# 2. finger to finger
fx.add(shaped(whoosh(.4, 1.0), [(0, .1), (.15, 1), (.4, 0)]), 1.92, .030, .2); [fx.add(silk(.16, 1.0, 30 + j), a, .020, p) for j, (a, p) in enumerate(((2.02, -.3), (2.30, .3), (2.62, -.3), (2.92, .3)))]; fx.add(low(creak(.2, 1.0, 230, 5), 1500), 2.5, .012, .2)
# 3. the judge looks from one to the other
fx.add(low(creak(.26, 1.0, 190, 6), 1400), 3.34, .020, -.3); fx.add(low(creak(.26, 1.0, 215, 7), 1400), 3.98, .020, .3); fx.add(silk(.2, 1.0, 33), 3.32, .012, 0); fx.add(silk(.2, 1.0, 34), 3.98, .012, 0); fx.add(fade(low(walla(1.3, 14), 1400), .05, .25), 3.3, .014, .2)
# 4-5. Chesapeake, Virginia
fx.add(fade(wind(4.8, 1.0, 14, 420), .15, .3), 4.6, .026, 0); yard(4.62, 4.6, .012, 21); fx.add(lark(1.0, 1.4, 6), 4.95, .007, -.5); fx.add(lark(1.0, 1.2, 9), 7.5, .006, .5); fx.add(chain(.5, 1.0, 3), 5.6, .006, .2)
[fx.add(low(soft(1.0, 40 + j), 1900), a - .01, .036 * (.8 + .4 * hsh(j, 40)), .06 * (-1) ** j) for j, a in enumerate([6.401, 6.734, 7.067, 7.4, 7.733, 8.066, 8.399, 8.732, 9.065])]; fx.add(paper(1.0, .2), 6.5, .010, 0)
# 6-7. seven pages, by hand
fx.add(fade(tube(6.9, 1.0), .1, .1), 9.36, .0035, .2); hallw(9.38, 4.7, .010, 31); fx.add(low(creak(.25, 1.0, 180, 8), 1400), 9.62, .014, 0); [fx.add(paper(1.0, .22), a, .014, p) for a, p in ((10.3, -.2), (11.34, .2))]
[fx.add(scribble(.17 + .1 * hsh(j, 3), 1.0, 60 + j), 11.66 + .205 * j, .030 * (.7 + .5 * hsh(j, 5)), -.1 + .03 * j) for j in range(11)]; fx.add(low(tap(1.0), 2200), 13.93, .034, .2)
# 8. himself, in the mirror
_n = int(3.0 * SR); fx.add(fade(low(room(3.0, 8)[:_n], 900), .1, .2), 14.1, .006, 0); [fx.add(gulp(1.0, 5 + j) * .6 + 0, a, .018, .4) for j, a in enumerate((14.62, 15.40, 16.22, 16.86))]; fx.add(silk(.18, 1.0, 41), 14.28, .024, .1); fx.add(silk(.18, 1.0, 42), 15.60, .024, .1); fx.add(low(tap(1.0), 1800), 15.74, .012, 0)
# 9. the night of July 1, 1993
fx.add(fade(low(walla(1.85, 51), 2200), .06, .12), 17.1, .024, .2); [fx.add(clink(1.0, 9 + j), a, v, p) for j, (a, v, p) in enumerate(((17.24, .012, -.5), (17.52, .010, .5), (18.06, .008, -.6)))]; fx.add(low(clack(1.0, 7), 3600), 17.40, .016, .6); fx.add(low(tkk(1.0, 1900, 4), 3600), 17.47, .020, .6); fx.add(silk(.16, 1.0, 43), 17.78, .014, .1); fx.add(gulp(1.0, 2), 18.30, .050, .1); fx.add(gulp(1.0, 4), 18.52, .044, .1)
# 10. arrested
fx.add(fade(chirp_siren(1.42, 1.0), .02, .12), 18.9, .016, -.35); fx.add(fade(crickets(1.4, 1.0, 2), .05, .1), 18.9, .007, .5); shoe(18.98, 20.2, .27, .036, 70, .2, 1900); fx.add(jingle(1.0, 4), 19.02, .018, .2); fx.add(jingle(1.0, 6), 19.72, .014, .2); fx.add(fade(filt(np.random.default_rng(6).standard_normal(int(.42 * SR)), 500, 3000), .01, .05) * .3, 19.36, .008, -.4); fx.add(buzzn(1.4, 1.0), 18.9, .0022, -.5)
# 11. behind bars
fx.add(bars(1.0), 20.74, .052, .2); fx.add(clang(1.0), 21.40, .170, 0); fx.add(boom(1.3, 1.0), 21.40, .060, 0); fx.add(low(rattle(.3, 1.0, 7), 2600), 21.46, .014, .3); [fx.add(low(tap(1.0), 1500), a, .022, p) for a, p in ((21.76, -.2), (21.80, .2))]; fx.add(jingle(1.0, 9), 21.96, .014, .5); shoe(20.4, 21.2, .36, .022, 80, 0, 1500)
# 12. it gets stranger
fx.add(fade(tube(2.6, 1.0), .1, .1), 22.2, .003, .2); typer(22.3, 24.4, 5, .007, -.6); fx.add(silk(.2, 1.0, 45), 22.9, .012, 0); fx.add(paper(1.0, .2), 23.7, .010, .5); fx.add(silk(.2, 1.0, 46), 23.92, .012, .1)
# 13. somebody else should pay
hallw(24.8, 3.1, .013, 61); fx.add(shaped(whoosh(.4, 1.0), [(0, .1), (.2, 1), (.4, 0)]), 25.04, .036, 0); [fx.add(silk(.2, 1.0, 50 + j), 25.1 + .06 * j, .022, .4 * (-1) ** j) for j in range(2)]; fx.add(gasp(12), 25.42, .026, 0); fx.add(riffle(2.0, 1.0, 4, 30), 25.78, .020, -.3); fx.add(till(1.0), 27.80, .034, -.2); fx.add(low(rattle(.18, 1.0, 5), 1800), 26.5, .012, 0)
# 14. nothing in them
fx.add(fade(tube(2.7, 1.0), .1, .1), 27.9, .003, .2); hallw(27.92, 2.6, .008, 71); fx.add(popx(1.0, 300), 28.44, .040, -.2); fx.add(popx(1.0, 340), 28.56, .040, .2); [fx.add(silk(.22, 1.0, 55 + j), a, .022, 0) for j, a in enumerate((28.0, 28.36, 28.94))]; fx.add(low(clink(1.0, 5), 3800), 29.02, .008, .3)
# 15. his left hand owes his right hand
fx.add(fade(low(room(1.45, 9), 900), .1, .2), 30.55, .006, 0); [fx.add(gulp(1.0, 15 + j) * .6, a, .016, .4) for j, a in enumerate((30.78, 31.62))]; fx.add(silk(.2, 1.0, 58), 30.62, .024, 0); fx.add(riffle(.42, 1.0, 9, 40), 31.0, .012, .1); fx.add(tap(1.0), 31.46, .020, 0)
# 16. twenty-three years, in a second and a half
fx.add(chain(.35, 1.0, 11), 32.02, .024, 0); fx.add(fade(wind(1.6, 1.0, 17, 520), .1, .15), 31.98, .030, 0); [fx.add(tkk(1.0, 1500 if j % 2 else 1180, 90 + j), 32.05 + 1.34 * (j / 23) ** .92, .020, .3 * (-1) ** j) for j in range(23)]
# 17. out
fx.add(shaped(chain(.82, 1.0, 13), [(0, .4), (.4, 1), (.82, .3)]), 33.26, .040, .2); fx.add(fade(low(wheels(.8, 1.0, 8), 900), .05, .1), 33.26, .034, .2); fx.add(low(slam(1.0), 1800), 34.0, .034, -.3); fx.add(fade(low(wheels(1.55, 1.0, 14), 1200), .05, .08), 33.5, .034, 0); fx.add(low(rattle(1.4, 1.0, 6), 3000), 33.55, .010, 0); [fx.add(low(soft(1.0, 100 + j), 1900), a - .01, .026 * (.8 + .4 * hsh(j, 100)), .06 * (-1) ** j) for j, a in enumerate([33.476, 33.703, 33.93, 34.157, 34.384, 34.611, 34.838])]; fx.add(thud(1.0, 9, 110), 35.04, .070, 0); fx.add(riffle(.3, 1.0, 12, 60), 35.12, .026, .1); fx.add(tap(1.0), 35.30, .034, .1); fx.add(till(1.0), 35.40, .020, .2); fx.add(lark(1.0, 1.3, 14), 34.3, .007, -.5); fx.add(fade(low(crowd(.8, 1.0, 9, .4), 900), .2, .3), 34.6, .004, .4)
# 18. chambers
[fx.add(tkk(1.0, 1300 if j % 2 else 1050, 120 + j), 36.1 + .5 * j, .012, -.5) for j in range(4)]; fx.add(paper(1.0, .22), 36.3, .020, 0); fx.add(low(creak(.25, 1.0, 190, 16), 1400), 36.92, .018, .1); fx.add(silk(.16, 1.0, 61), 37.24, .012, -.1); fx.add(silk(.16, 1.0, 62), 37.62, .012, .1)
# 19. dismissed
fx.add(silk(.3, 1.0, 63), 38.2, .018, .2); fx.add(stampx(1.0), 38.78, .190, 0); fx.add(boom(1.3, 1.0), 38.78, .070, 0); fx.add(low(rattle(.2, 1.0, 5), 1800), 38.80, .016, .2); fx.add(squelch(.12, 1.0), 38.93, .012, 0); fx.add(silk(.25, 1.0, 64), 39.05, .012, .2); [fx.add(tkk(1.0, 1300 if j % 2 else 1050, 130 + j), 39.4 + .5 * j, .009, -.5) for j in range(2)]
# 20. mail call
fx.add(fade(tube(2.9, 1.0), .1, .1), 40.42, .003, .2); hallw(40.44, 2.8, .010, 81); fx.add(silk(.2, 1.0, 65), 40.55, .016, -.2); fx.add(paper(1.0, .2), 41.30, .030, 0); fx.add(rip(1.0, 6), 41.80, .020, .1); fx.add(paper(1.0, .3), 41.98, .034, .1); fx.add(paper(1.0, .16), 42.66, .012, .1)
# 21. one folder among hundreds
fx.add(shaped(whoosh(.8, 1.0), [(0, .3), (.4, .8), (.8, 0)]), 43.3, .026, .2); [fx.add(low(tkk(1.0, 900 + 40 * j, 30 + j), 2600), 43.36 + .075 * j, .012, .5 - .1 * j) for j in range(10)]; fx.add(low(scrape(.42, 1.0, 21), 3200), 44.02, .030, -.1); fx.add(paper(1.0, .3), 44.50, .034, 0); fx.add(low(tap(1.0), 1700), 45.04, .044, 0)
# 22. in all the papers
fx.add(fade(traffic(3.0, 1.0), .06, .2), 45.6, .030, .3); fx.add(fade(low(walla(2.9, 91), 1900), .06, .2), 45.62, .014, -.3); [fx.add(paper(1.0, .22), a, v, p) for a, v, p in ((45.7, .028, -.3), (46.62, .030, .3), (47.6, .014, -.3))]; fx.add(shaped(passby(1.8, 1.0), [(0, 1), (1.8, 1)]), 46.4, .022, .1); fx.add(horn2(.14, 415, 1.0), 46.95, .008, .6); fx.add(giggle(1.0, 40, 330), 47.86, .010, -.3); shoe(45.8, 48.3, .42, .012, 140, .5, 1700)
# 23. on the courthouse steps
fx.add(fade(traffic(2.8, 1.0, 5), .06, .2), 48.55, .020, -.2); fx.add(flap(.5, 1.0, 16), 49.3, .010, .5); fx.add(silk(.2, 1.0, 71), 48.98, .014, 0); fx.add(silk(.2, 1.0, 72), 49.95, .014, 0); [fx.add(coo(1.0, 5 + j, 300), a, .006, .6) for j, a in enumerate((49.1, 50.4))]
# 24-25. Brock v. Brock v. Virginia
hallw(51.3, 4.3, .015, 101); fx.add(shaped(whoosh(.4, 1.0), [(0, .1), (.15, 1), (.4, 0)]), 51.28, .030, -.2); [fx.add(silk(.16, 1.0, 80 + j), a, .020, p) for j, (a, p) in enumerate(((51.5, -.3), (51.86, .3), (52.3, -.3), (52.8, .3), (53.36, -.3), (53.42, .3)))]; fx.add(gasp(17), 53.72, .018, 0); fx.add(silk(.22, 1.0, 88), 55.06, .024, -.3); fx.add(silk(.22, 1.0, 89), 55.10, .024, .3); fx.add(shaped(whoosh(.2, 1.0), [(0, .1), (.15, 1), (.2, .3)]), 55.33, .030, .2)
fx.add(gavel(1.0), 55.52, .260, .05); fx.add(boom(1.4, 1.0), 55.52, .060, 0); fx.add(fade(low(walla(1.2, 111), 1500), .1, .4), 55.7, .012, 0); fx.add(silk(.2, 1.0, 91), 55.60, .018, 0); fx.add(silk(.2, 1.0, 92), 56.32, .018, 0)
'''
LIB = open('muslib.txt').read()
MUS = LIB + open('nm/muslib2.txt').read() + r'''
_NN = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
midi = lambda q: _NN.index(q[:-1]) + 12 * (int(q[-1]) + 1)
name = lambda m: _NN[m % 12] + str(m // 12 - 1)
inv = lambda seq, ax='D4', sh=0: [(name(2 * midi(ax) - midi(a) + sh), b, d) for a, b, d in seq]   # the same tune upside down
def snr(vel=1.0, seed=1, d=.16): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(.8 * filt(r.standard_normal(n), 900, 8500) * np.exp(-t * 26) + .7 * np.sin(2 * np.pi * np.cumsum(205 * (1 + .4 * np.exp(-t * 60))) / SR) * np.exp(-t * 34))
def sroll(t0, t1, v0, v1, pan=.1): N_ = int((t1 - t0) * 24); [put(snr(v0 + (v1 - v0) * (j / N_) ** 1.5, 40 + j, .10), t0 + j / 24, 1.0, pan) for j in range(N_)]
def harmo(f, d, v=.2, bend=0.0):   # a blues harp: two reeds beating, a hand opening and closing over it
    n = int((d + .08) * SR); t = tt(n); fr = f * 2 ** (-bend * np.exp(-t / .10) / 12); x = sum((2 * ((np.cumsum(fr * k) / SR) % 1) - 1) for k in (1, 1.004)); w = .5 + .5 * np.sin(2 * np.pi * 5.2 * t); return v * norm(.7 * filt(x, 300, 1500, 2) + (.25 + .5 * w) * filt(x, 1500, 4200, 2)) * np.minimum(1, t / .025) * np.clip((d + .08 - t) / .08, 0, 1)
hm = lambda seq, t0, bt, v=.2, pan=-.2, bend=1.0: [put(harmo(hz(a), d * bt, v, bend if k % 2 == 0 else 0.0), t0 + b * bt, 1.0, pan) for k, (a, b, d) in enumerate(seq)]
cele = lambda seq, t0, bt, v=.2, pan=.1: [put(celesta(hz(a), max(.8, d * bt * 1.8), v), t0 + b * bt, 1.0, pan) for a, b, d in seq]
plain = lambda seq, t0, bt, v=.24: tune(clar, seq, t0, v, bt, -.34)        # the plaintiff
defen = lambda seq, t0, bt, v=.30: tune(bassoon, seq, t0, v, bt, .34)      # the defendant
def oom(t0, n, bt, v=.34, R=('D2', 'A1', 'D2', 'A1', 'G2', 'D2', 'A1', 'A1'), C=(('F3', 'A3'), ('F3', 'A3'), ('F3', 'A3'), ('F3', 'A3'), ('G3', 'B3'), ('G3', 'B3'), ('G3', 'C#4'), ('E3', 'G3')), off=.17, br_=.07):   # a tiptoeing bass, plucked chords on the off-beat, brushes
    for k in range(n): put(ub(hz(R[k % len(R)]), bt * .8, v), t0 + bt * k); [put(pizz(hz(x), vel=off), t0 + bt * (k + .5), 1.0, .2) for x in C[k % len(C)]]; put(brush(br_), t0 + bt * (k + .5), 1.0, .1)
T1 = [('D4', 0, .45), ('F4', .5, .45), ('A4', 1, .45), ('G4', 1.5, .22), ('F4', 1.75, .22), ('E4', 2, .45), ('G4', 2.5, .45), ('F4', 3, .9)]      # the claim
T2 = [('D4', 0, .45), ('F4', .5, .45), ('A4', 1, .45), ('C5', 1.5, .45), ('B4', 2, .22), ('A4', 2.25, .22), ('G4', 2.5, .45), ('A4', 3, .95)]
HD = [('D4', 0, .45), ('F4', .5, .45), ('A4', 1, .45), ('G4', 1.5, .45)]
up8 = lambda seq: tr(seq, 1)
# 1. the claim ... and the answer
q = .485; put(timp(hz('D2'), .8), 0); put(cymbal(.22, 1.4), 0, 1.0, .2); oom(0, 4, q, .40); plain(up8(HD), 0.0, q, .30); defen(inv(HD, 'D4', -12), 2 * q, q, .40)
# 2. both at once: the tune argues with itself
q = 1.26 / 4; plain(up8(T1), 1.94, q, .28); defen(inv(T1, 'D4', -12), 1.94, q, .38); [put(pizz(hz(x), vel=.30), 1.94 + q * j, 1.0, -.1) for j, x in enumerate(['D2', 'G2', 'A2', 'C#3'])]; sroll(2.5, 3.18, .02, .14); put(timp(hz('D2'), .5), 1.94)
# 3. the judge: left ... right ... five million
put(pizz(hz('D2'), vel=.40), 3.22); tune(clar, [('A4', 0, .10), ('B4', .11, .10), ('C5', .22, .10), ('D5', .33, .20)], 3.30, .24, 1.0, -.3); tune(bassoon, [('G3', 0, .10), ('F3', .11, .10), ('E3', .22, .10), ('D3', .33, .24)], 3.94, .34, 1.0, .3); put(pizz(hz('A1'), vel=.40), 3.94); put(tremolo(['D3', 'G#3', 'B3'], .62, .16, 11, 1700, .1, .05), 3.96)
# 4-5. a prison in the Virginia pines
put(pad(['D2', 'A2', 'F3', 'B3'], 1.5, .8, .2, .3), 4.6, .30); hm([('A4', 0, .9), ('F4', 1, .45), ('G4', 1.5, .45), ('D4', 2, 1.6)], 4.68, .40, .24); put(ub(hz('D2'), .9, .40), 4.62); put(rev_cymbal(.7, .16), 5.42)
q = 3.25 / 6; oom(6.1, 6, q, .42, R=('D2', 'F2', 'G2', 'G#2', 'A2', 'C3')); stl([('D4', 0, .5), ('F4', .5, .45), ('G4', 1, .3), ('G#4', 1.33, .3), ('A4', 1.66, .9), ('C5', 3, .45), ('A4', 3.5, .45), ('G4', 4, .45), ('F4', 4.5, .4), ('D4', 5, .9)], 6.1, q, .30, .2)
# 6. he has an idea
q = 2.27 / 4; oom(9.35, 4, q, .32, off=.13, br_=.05); plain(T1, 9.35, q, .24)
# 7. plaintiff: ... defendant: ...
q = 2.46 / 16; [put(pizz(hz(x), vel=.17 + (.07 if j % 4 == 0 else 0)), 11.62 + q * j, 1.0, .1) for j, x in enumerate(['D3', 'A3', 'F3', 'A3'] * 2 + ['G3', 'B3', 'D4', 'B3'] + ['A2', 'E3', 'G3', 'C#4'])]; plain(up8([('D4', 0, .22), ('F4', .25, .22), ('A4', .5, .22), ('G4', .75, .22), ('F4', 1, .7)]), 11.68, .62, .22); defen([('D3', 0, .22), ('B2', .25, .22), ('G2', .5, .22), ('A2', .75, .22), ('B2', 1, .9)], 12.90, .62, .36); put(ub(hz('D2'), .7, .36), 11.62); put(ub(hz('G2'), .7, .34), 12.85); put(timp(hz('A1'), .4), 13.93)
# 8. the mirror: the same tune, right way up and upside down, in step
q = 3.02 / 6; put(pad(['D2', 'A2', 'E3'], 2.9, .7, .2, .4), 14.08, .26); M8 = [('D5', 0, .9), ('F5', 1, .45), ('G5', 1.5, .45), ('A5', 2, .9), ('F5', 3, .45), ('E5', 3.5, .45), ('G5', 4, .9), ('F5', 5, .9)]
[put(vibe(hz(a), 1.3, .17), 14.08 + b * q, 1.0, -.45) for a, b, d in M8]; [put(vibe(hz(a), 1.5, .20), 14.08 + b * q, 1.0, .45) for a, b, d in inv(M8, 'D5', -12)]; plain([(a, b, d) for a, b, d in tr(M8, -1)], 14.08, q, .17); defen(inv(M8, 'D5', -24), 14.08, q, .24); [put(pizz(hz('D2'), vel=.30), a) for a in (14.30, 15.62)]; put(tremolo(['D3', 'G#3', 'B3'], .85, .16, 10, 1600, .4, .06), 16.24)
# 9. a jukebox, one July night
q = 1.8 / 6; [put(ub(hz(x), q * .8, .40), 17.1 + q * j) for j, x in enumerate(['G2', 'D2', 'G2', 'D2', 'C2', 'D2'])]; [put(pizz(hz(x), vel=.20), 17.1 + q * (j + .5), 1.0, .2) for j in range(6) for x in (('B3', 'D4', 'G4'), ('B3', 'D4', 'G4'), ('B3', 'D4', 'G4'), ('B3', 'D4', 'G4'), ('C4', 'E4', 'G4'), ('C4', 'F#4', 'A4'))[j]]; [put(brush(.10), 17.1 + q * (j + .5)) for j in range(6)]; stl([('D5', 0, .45), ('E5', .5, .3), ('G5', .85, .9), ('E5', 2, .45), ('D5', 2.5, .45), ('B4', 3, .9), ('C5', 4, .45), ('A4', 4.5, .45), ('G4', 5, .9)], 17.1, q, .30, .2, .06)
# 10. blue lights
put(timp(hz('D2'), .9), 18.9); put(boom(1.4, 1.0), 18.9, .26); q = 1.4 / 8; [put(strings([hz(x)], q * 1.05, .26 if j % 2 == 0 else .18, .012, .05, 1900), 18.9 + q * j, 1.0, -.15) for j, x in enumerate(['D2', 'D#2', 'D2', 'D#2', 'F2', 'E2', 'D#2', 'C#2'])]; put(tremolo(['D3', 'G#3', 'D#4'], 1.35, .24, 12, 1800, .1, .06), 18.92); sroll(19.4, 20.28, .02, .10); defen([('D3', 0, .3), ('C#3', .35, .3), ('C3', .7, .5)], 18.98, 1.0, .30)
# 11. and that was that
put(tremolo(['A2', 'D#3', 'A3'], 1.06, .22, 9, 1500, .2, .04), 20.32); put(riser(.9, .3, 90, 2200), 20.48, .14); put(timp(hz('D2'), 1.0, 2.2), 21.40); st(['D2', 'A2', 'D3', 'F3'], 21.40, .7, .40, .012, .25, 2100); br([('D2', 0, .6)], 21.40, 1.0, .36, -.2, 1500); hm([('F4', 0, .22), ('D4', .28, .40)], 21.66, 1.0, .20, .2)
# 12. it gets stranger
q = 2.6 / 5; oom(22.2, 5, q, .36, R=('D2', 'F2', 'G2', 'G#2', 'A2'), C=(('F3', 'A3'), ('F3', 'A3'), ('G3', 'B3'), ('G#3', 'B3'), ('G3', 'C#4'))); plain(up8([('A3', 0, .2), ('B3', .25, .2), ('C4', .5, .45), ('B3', 1, .45), ('C4', 1.5, .2), ('D4', 1.75, .2), ('F4', 2, .8), ('G#4', 3.1, .45), ('A4', 3.7, 1.0)]), 22.2, q, .22); put(rev_cymbal(.7, .20), 24.08)
# 13. up, and up, and up, to five million
put(timp(hz('D2'), .7), 24.8); plain(up8(HD), 24.8, .13, .26); defen(inv(HD, 'D4', -12), 24.8, .13, .36); put(pizz(hz('D2'), vel=.40), 25.42); q = 2.1 / 12
for j in range(12): r = midi('D2') + j; [put(strings([hz(name(r + k))], q * 1.02, (.13 + .011 * j) * g, .012, .05, 1500 + 90 * j), 25.75 + q * j, 1.0, -.2 + .2 * i) for i, (k, g) in enumerate(((0, 1.2), (12, .8), (15, .7)))]; put(pizz(hz(name(r + 24)), vel=.16 + .012 * j), 25.75 + q * j, 1.0, .25)
sroll(26.6, 27.84, .02, .14); br([('A3', 0, .5), ('C#4', .5, .5)], 26.85, 1.0, .30, .1, 2600); put(timp(hz('D2'), .7), 26.97); put(glock(hz('D6'), .9, .14), 27.82, 1.0, .3)
# 14. ... out of these
wah('A3', 'G#3', 28.46, .34, .34); wah('F3', 'D3', 28.98, .62, .34); q = 2.65 / 5; [put(pizz(hz(x), vel=.30), 27.9 + q * j, 1.0, -.1) for j, x in enumerate(['D2', 'A1', 'D2', 'A#1', 'A1'])]; defen([('F3', 0, .45), ('E3', .5, .45), ('D3', 1, .9)], 29.62, .42, .30); [put(pizz(hz(x), vel=.13), 27.9 + q * (j + .5), 1.0, .25) for j in range(5) for x in ('F3', 'A3')]
# 15. from himself, to himself
q = 1.45 / 4; plain(up8(HD), 30.55, q, .22); defen(inv(HD, 'D4', -12), 30.55 + .5 * q, q, .32); [put(vibe(hz(x), 1.0, .14), 30.55 + q * j, 1.0, .4 * (-1) ** j) for j, x in enumerate(['D5', 'A4', 'F5', 'E5'])]; put(pizz(hz('D2'), vel=.32), 30.55); put(pizz(hz('G2'), vel=.30), 30.55 + 2 * q)
# 16. the years go by
_yr = lambda j: 32.05 + 1.34 * (j / 23) ** .92; [put(celesta(hz(name(midi('D4') + (0, 2, 3, 5, 7, 9, 10)[j % 7] + 12 * (j // 7))), .7, .16), _yr(j), 1.0, .3 * (-1) ** j) for j in range(23)]; put(pad(['D2', 'A2', 'F3', 'C4'], 1.5, .8, .2, .2), 31.98, .28); put(riser(1.2, .3, 200, 4000), 32.2, .10); osti_ = [put(strings([hz(x)], .19, .17 + .012 * j, .012, .05, 1700), 32.0 + .181 * j, 1.0, -.15) for j, x in enumerate(['D2', 'D2', 'F2', 'F2', 'G2', 'G2', 'A2', 'A2'])]
# 17. ... and he pays it back. Sure he does.
q = 2.55 / 5; st(['G2', 'D3', 'B3', 'G4'], 33.45, 1.05, .28, .10, .2, 2100); st(['D2', 'A2', 'F#3', 'D4'], 34.47, 1.45, .28, .08, .15, 2100); [put(ub(hz(x), q * .8, .36), 33.45 + q * j) for j, x in enumerate(['G2', 'D2', 'D2', 'A1', 'D2'])]; stl([('B4', 0, .45), ('D5', .5, .45), ('G5', 1, .9), ('F#5', 2, .45), ('E5', 2.5, .45), ('D5', 3, 1.6)], 33.45, q, .30, .2); [put(brush(.08), 33.45 + q * (j + .5)) for j in range(5)]; put(glock(hz('F#6'), .9, .13), 35.40, 1.0, .3); put(glock(hz('A6'), .9, .10), 35.50, 1.0, .3)
# 18. the judge wasn't convinced
put(tremolo(['D2', 'A2'], .92, .18, 8, 1000, .1, .1), 36.02); [put(pizz(hz(x), vel=.28), a) for x, a in (('D2', 36.02), ('F2', 36.52), ('G#2', 36.95))]; defen([('D3', 0, .16), ('C#3', .34, .16), ('D3', .68, .16), ('A2', 1.0, .3)][:2], 37.22, 1.0, .32); [put(pizz(hz('A1'), vel=.34), a) for a in (37.24, 37.58)]; put(rev_cymbal(.8, .26), 37.98)
# 19. dismissed
put(timp(hz('D2'), 1.0, 2.2), 38.78); put(boom(1.6, 1.0), 38.78, .26); st(['D2', 'A2', 'F3', 'D4'], 38.78, .62, .44, .012, .25, 2300); br([('D3', 0, .5), ('D2', 0, .5)], 38.78, 1.0, .40, -.2, 2100); [put(pizz(hz(x), vel=.28), 39.42 + .165 * j, 1.0, .1) for j, x in enumerate(['D4', 'C4', 'B3', 'A3', 'G3', 'F3'])]
# 20. his copy
q = .72; st(['D3', 'A3', 'F4'], 40.42, 1.4, .18, .15, .2, 1600); st(['G2', 'D3', 'B3'], 41.86, 1.36, .18, .15, .25, 1600); plain(T1[:3] + [('G4', 1.5, .45), ('F4', 2.05, .35), ('E4', 2.4, .35), ('D4', 2.75, 1.1)], 40.46, q, .24); defen([('D3', 0, .9), ('A2', 1, .8), ('G2', 2, .9), ('A2', 3, .8)], 40.46, q, .22); wah('F3', 'E3', 42.44, .7, .24)
# 21. filed under B
q = .115; [put(pizz(hz(x), vel=.15 + (.07 if j % 4 == 0 else 0)), 43.3 + q * j, 1.0, .3 - .03 * j) for j, x in enumerate((['D3', 'A3', 'D4', 'A3'] * 2 + ['F3', 'C4', 'F4', 'C4'] + ['G3', 'D4', 'G4', 'D4'] + ['A3', 'E4', 'G4', 'C#5']))]; put(ub(hz('D2'), .8, .34), 43.3); put(ub(hz('F2'), .4, .34), 44.22); put(ub(hz('G2'), .4, .34), 44.68); put(ub(hz('A2'), .4, .34), 45.14); hrp(['A3', 'C#4', 'E4', 'G4', 'A4', 'C#5', 'E5', 'G5'], 44.56, .055, .18); put(timp(hz('D2'), .5), 45.04)
# 22. all over the papers: the two of them, playing it together at last
q = 2.95 / 8; put(cymbal(.32, 1.8), 45.6, 1.0, .2); put(timp(hz('D2'), .7), 45.6); oom(45.6, 8, q, .40, br_=.10); [put(snr(.045 + .03 * (j % 2), 60 + j), 45.6 + q * (j + .5), 1.0, .1) for j in range(8)]; plain(up8(T1), 45.6, q, .28); plain(up8(T2), 45.6 + 4 * q, q, .28); defen(tr(T1, -1), 45.6, q, .28); defen(tr(T2, -1), 45.6 + 4 * q, q, .28); tune(fiddle, up8(T1), 45.6, .10, q, .05); tune(fiddle, up8(T2), 45.6 + 4 * q, .11, q, .05)
# 23. that's right
q = 2.75 / 5; oom(48.55, 5, q, .32, off=.14, br_=.06); hm([('A4', 0, .45), ('G4', .5, .45), ('F4', 1, .45), ('D4', 1.5, .9), ('F4', 3, .3), ('G4', 3.33, .3), ('G#4', 3.66, .3), ('A4', 4, .85)], 48.55, q, .20)
# 24. himself, against himself
q = .5; put(timp(hz('D2'), .6), 51.3); plain(up8(T1), 51.3, q, .26); defen(inv(T1, 'D4', -12), 51.3, q, .36); [put(pizz(hz(x), vel=.32), 51.3 + q * j, 1.0, -.1) for j, x in enumerate(['D2', 'G2', 'A2', 'C#3'])]; sroll(52.2, 53.26, .02, .10)
# 25. and the two of them, against Virginia
q = .37; put(timp(hz('D2'), .7), 53.3); [put(strings([hz(x)], q * .5, .22 + .012 * j, .012, .05, 1900), 53.3 + q * .5 * j, 1.0, -.15) for j, x in enumerate(['D2', 'D2', 'F2', 'F2', 'G2', 'G2', 'G#2', 'G#2', 'A2', 'A2', 'A2', 'A2'])]; plain(up8([('D4', 0, .45), ('F4', .5, .45), ('A4', 1, .45), ('G4', 1.5, .45), ('A4', 2, .45), ('C5', 2.5, .45), ('B4', 3, .45), ('C#5', 3.5, .45), ('E5', 4, 1.6)]), 53.3, q, .26); defen([('D3', 0, .45), ('F3', .5, .45), ('A3', 1, .45), ('G3', 1.5, .45), ('A3', 2, .45), ('C4', 2.5, .45), ('B3', 3, .45), ('A3', 3.5, .45), ('A3', 4, 1.6)], 53.3, q, .28); br([('A3', 0, .55), ('C#4', 0, .55)], 54.8, 1.0, .28, .1, 2500); sroll(54.4, 55.44, .03, .18); put(rev_cymbal(.9, .30), 54.6)
put(timp(hz('D2'), 1.0, 2.0), 55.52); st(['D2', 'A2', 'F#3', 'D4', 'A4'], 55.52, .16, .44, .008, .10, 2600); put(cymbal(.30, 1.4), 55.52, 1.0, .2)
plain(up8([('A4', 0, .13), ('D4', .16, .2)]), 55.92, 1.0, .24); defen(inv([('A4', 0, .13), ('D4', .16, .2)], 'D4', -12), 56.34, 1.0, .36); [(put(pizz(hz(x), vel=v), a)) for x, v, a in (('D2', .44, 56.72), ('A2', .28, 56.72), ('D3', .24, 56.72), ('F#3', .20, 56.72))]; put(glock(hz('D6'), .8, .12), 56.72, 1.0, .3)
'''
P2 = P2.replace('48.4', '57.4').replace('FXENV = [(0, 1.3), (57.4, 1.3)]', 'FXENV = [(0, 1.0), (56.7, 1.0), (57.3, 0.3), (57.4, 0.0)]')
P3 = P3.replace('48.4', '57.4').replace('MENV = [(0, 1.0), (57.4, 1.0)]', 'MENV = [(0, 1.0), (55.5, 1.0), (55.8, 1.25), (57.1, 1.1), (57.36, 0.0), (57.4, 0.0)]').replace('v_db - 13 - m_db', 'v_db - 10.5 - m_db')
i = P3.index('IN = [('); j = P3.index('amb = reverb')
P3 = P3.replace('fx.y *= 2.5', 'fx.y *= 3.5'); i = P3.index('IN = [('); j = P3.index('amb = reverb'); P3 = P3[:i] + """OUT = [(4.55, 9.35, 1), (18.9, 20.3, 1), (31.95, 36.0, 1), (45.55, 51.3, 1)]; bed(air(70, 650), OUT, 0.0055, -0.35); bed(air(90, 1400), OUT, 0.0040, 0.35)   # open air
INS = [(-0.3, 4.6, 1), (9.35, 18.9, 1), (20.3, 32.0, 1), (36.0, 45.6, 1), (51.3, 57.3, 1)]; bed(air(60, 420), INS, 0.0050, 0.1); bed(room(DUR, 34)[:N], INS, 0.0040, -0.2)
""" + P3[j:]
open('body_main.py', 'w').write(HEAD + P1 + SFX + P2 + MUS + P3)
